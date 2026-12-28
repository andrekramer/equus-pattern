"""Independent path checks and symmetries for the two-hand experiment."""

from collections import defaultdict
from itertools import product
from math import fsum
import unittest

from escape import evaluate
from roles import (LAST, MID, RED, Pair, advance, frozen, orientation, probe, schedule,
                   select, train, transition)


def short_histories():
    """Four readings, eight fair step proposals and either initial leader."""
    law = defaultdict(float)
    # The first two readings favour blue. The final two favour red.
    for active, cues in product((0, 1), product("RB", repeat=4)):
        hits = sum(c == wanted for c, wanted in zip(cues, "BBRR"))
        weight = (0.9**hits * 0.1**(4 - hits)) / (2 * 256)
        for steps in product((-1, 1), repeat=8):
            pair = [MID, MID]
            leader = active
            previous = None
            for i, cue in enumerate(cues):
                def score(j):
                    return RED[j] if cue == "R" else 1 - RED[j]

                other = 1 - leader
                if score(pair[other]) <= score(pair[leader]):
                    previous = None
                elif previous == other:
                    leader, previous = other, None
                else:
                    previous = other
                for move in steps[2*i:2*i+2]:
                    j = max(0, min(LAST, pair[leader] + move))
                    if score(j) > score(pair[leader]):
                        pair[leader] = j
            law[Pair(tuple(pair), leader, previous is not None)] += weight
    return law


class RolesTest(unittest.TestCase):
    def test_complete_short_histories(self):
        results = list(train(MID, "compete", False, 0.9, [True, True, False, False]))
        actual = results[-1][0]
        expected = short_histories()
        self.assertEqual(set(actual), set(expected))
        for state in expected:
            self.assertAlmostEqual(actual[state], expected[state], places=12)

    def test_slot_and_colour_symmetry(self):
        def swap(p):
            return Pair(p.angles[::-1], 1 - p.active, p.pending, p.signs[::-1])

        def reflect(p):
            return Pair(tuple(LAST - j for j in p.angles), p.active, p.pending,
                        tuple(-s for s in p.signs))

        for i, j, a, pending in product(range(LAST + 1), range(LAST + 1), (0, 1), (False, True)):
            p = Pair((i, j), a, pending, (1, -1))
            for cue, rev in (("B", "R"), ("R", "B")):
                moves = transition(p, cue, "compete", True)
                self.assertEqual({swap(q): w for q, w in moves},
                                 dict(transition(swap(p), cue, "compete", True)))
                self.assertEqual({reflect(q): w for q, w in moves},
                                 dict(transition(reflect(p), rev, "compete", True)))

    def test_roles_reverse_with_the_readings(self):
        for motion in (False, True):
            br = schedule(2)
            _, forward = list(train(MID, "compete", motion, 0.9, br, first=0))[-1]
            _, reverse = list(train(MID, "compete", motion, 0.9,
                                    [not b for b in br], first=0))[-1]
            self.assertAlmostEqual(forward.blue0, reverse.blue1)
            self.assertAlmostEqual(forward.blue1, reverse.blue0)
            self.assertGreater(forward.blue0, forward.blue1)
            self.assertAlmostEqual(forward.cost, reverse.cost)

    def test_votes_and_trial_allocation(self):
        p = Pair((2, 6), 0)
        voted = select(p, "B", "compete")
        self.assertEqual(voted, p._replace(pending=True))
        self.assertEqual(select(voted, "B", "compete"), Pair((2, 6), 1))
        self.assertFalse(select(Pair((3, 3), 1, True), "R", "compete").pending)
        self.assertEqual(transition(p, "B", "pause", False), ((voted, 1.0),))
        for policy, expected in (("compete", (1, 0)), ("one", (0.5, 0)),
                                 ("share", (0.5, 0.5))):
            moves = transition(p, "B", policy, False)
            displacement = tuple(fsum(w * (q.angles[j] - p.angles[j]) for q, w in moves)
                                 for j in (0, 1))
            self.assertEqual(displacement, expected)

    def test_frozen_opposites_recover_original_selector(self):
        for blue in (True, False):
            base = evaluate("confirm", 1.0, 0.9, blue, False)
            cost, correct = frozen(Pair((0, LAST), 0), "compete", 0.9, blue, 12)
            self.assertAlmostEqual(cost, base.cost)
            self.assertAlmostEqual(correct, base.last_blue if blue else 1 - base.last_blue)

    def test_probe_keeps_the_two_futures_paired(self):
        # Half of pairs can only play red, half only blue. None can play both.
        law = {Pair((0, 0), 0): 0.5, Pair((LAST, LAST), 0): 0.5}
        h = probe(law, "compete", 0.9)
        self.assertAlmostEqual(h.blue_correct, 0.5)
        self.assertAlmostEqual(h.red_correct, 0.5)
        self.assertEqual(h.both_correct, 0)
        self.assertAlmostEqual(h.mean_cost, h.erased_cost)

    def test_continuity_counts_first_loss_even_if_repaired(self):
        p = Pair((3, 8), 0)
        law, kept = advance({p: 1}, {p: 1}, "compete", False, True, 1)
        self.assertAlmostEqual(fsum(kept.values()), 0.25)
        law, kept = advance(law, kept, "compete", False, False, 1)
        self.assertGreater(fsum(w for q, w in law.items() if orientation(q)), 0.25)
        self.assertAlmostEqual(fsum(kept.values()), 0.25)


if __name__ == "__main__":
    unittest.main()
