"""Independent path checks for the one-report intervention."""

from itertools import product
from math import fsum, log, prod
from statistics import mean
import unittest

from evaluate_norm import populations
from feedback_price import BB, JOBS, MISS, PASS, P_PASS, fork, study, unrestricted
from learn_norm import Gate, choose, cost, evaluate, miss_chance, start_at, transition


def path_kl(issued, q):
    """Enumerate auxiliary scoring draws. No row-KL or transition recursion."""
    terms = []
    for draws in product((False, True), repeat=len(issued)):
        path = prod(k if red else 1-k for k, red in zip(issued, draws))
        reference = prod(q if red else 1-q for red in draws)
        if path:
            terms.append(path * log(path/reference))
    return fsum(terms)


def enumerate_fork(gate, first_miss, reopen, ticks):
    """Sum over jobs, future cues and delayed reports without merging histories."""
    mass, total = 0., 0.
    first = choose(gate, start_at(.5), "B", False)
    second = transition(first.state, "B", 1 if reopen else 3)
    for q, prior, blue in JOBS:
        m = miss_chance(first.red, q)
        for cues in product("BR", repeat=ticks-2):
            for bills in product((False, True), repeat=ticks-2):
                weight = prior * blue**2 * (m if first_miss else 1-m)
                move = second
                issued = [move.red]
                for cue, miss in zip(cues, bills):
                    chance = miss_chance(move.red, q)
                    weight *= (blue if cue == "B" else 1-blue) * (chance if miss else 1-chance)
                    move = choose(gate, move.state, cue, miss)
                    issued.append(move.red)
                mass += weight
                total += weight * path_kl(issued, q)
    return mass, total/mass


class FeedbackPriceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.winners = populations()["feedback_winner"]

    def test_conditioning_before_the_fork(self):
        self.assertAlmostEqual(fsum(BB), .29)
        self.assertAlmostEqual(P_PASS, .838480500777266)
        self.assertAlmostEqual(BB[2]/fsum(BB), 1/232)
        for gate in set(self.winners.values()):
            (hold, reopen), _ = fork(gate)
            self.assertEqual((hold.red, hold.state.run), (.5, -2))
            self.assertAlmostEqual(reopen.red, .1751815304599687)
            self.assertEqual(reopen.state.run, 0)
        with self.assertRaises(ValueError):
            fork(Gate(1, 1, 1, 1))

    def test_path_charge_including_endpoints(self):
        issued = (1., 0., .5, .34)
        for q, _, _ in JOBS:
            self.assertAlmostEqual(path_kl(issued, q), fsum(cost(k, q) for k in issued))

    def test_all_short_histories_and_scoring_paths(self):
        gate = Gate(4, 2, 3, 1)
        row = study(gate, ticks=5)[-1]
        for miss, reopen in product((False, True), repeat=2):
            mass, loss = enumerate_fork(gate, miss, reopen, 5)
            self.assertAlmostEqual(mass, fsum(MISS if miss else PASS))
            table = ((row.hold_pass, row.reopen_pass), (row.hold_miss, row.reopen_miss))
            self.assertAlmostEqual(loss, table[miss][reopen], places=11)

    def test_against_original_unforced_evaluator(self):
        for gate in set(self.winners.values()):
            for ticks in (2, 7, 12):
                total = 0.
                for w, (q, _, _) in zip(BB, JOBS):
                    _, score = evaluate(gate, .5, q, ticks=ticks, prefix="BB")
                    total += w * (score.cost - cost(.5, q))
                self.assertAlmostEqual(study(gate)[ticks-2].learned, total/fsum(BB), places=10)

    def test_horizon_and_learned_saving(self):
        runs = [study(gate) for gate in self.winners.values()]
        self.assertEqual(len(runs), 64)
        for rows in runs:
            for row in rows:
                self.assertGreaterEqual(row.price, 0)
                self.assertLessEqual(row.saved, row.price)
                self.assertLess(row.reopen_miss, row.hold_miss)
                if row.last_tick <= 6:
                    self.assertLess(row.reopen_pass, row.hold_pass)
                    self.assertEqual(row.price, 0)
                if row.last_tick >= 8:
                    self.assertLess(row.hold_pass, row.reopen_pass)
                    self.assertAlmostEqual(row.price, min(P_PASS*(row.reopen_pass-row.hold_pass),
                                                          (1-P_PASS)*(row.hold_miss-row.reopen_miss)))
        self.assertEqual(sum(rows[5].price > 0 for rows in runs), 43)
        final = [rows[-1] for rows in runs]
        self.assertTrue(all(row.common_action == "hold" for row in final))
        self.assertEqual(sum(row.learned == row.informed for row in final), 63)
        self.assertAlmostEqual(mean(row.price for row in final), .51228594927028)
        self.assertAlmostEqual(mean(row.saved for row in final), .50310814590391)

    def test_any_row_is_a_different_one_step_problem(self):
        for weights in (PASS, MISS, BB):
            k, minimum = unrestricted(weights)
            for other in (k-.001, k+.001, 0., .5, 1.):
                other_cost = fsum(w*cost(other, q) for w, (q, _, _) in zip(weights, JOBS))
                self.assertGreater(other_cost/fsum(weights), minimum)
        gap = unrestricted(BB)[1] - (P_PASS*unrestricted(PASS)[1] + (1-P_PASS)*unrestricted(MISS)[1])
        self.assertAlmostEqual(gap, .03884678863932)


if __name__ == "__main__":
    unittest.main()
