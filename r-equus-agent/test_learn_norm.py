"""Check the learning experiment against scalar replays and full short histories."""

from itertools import product
from math import log
import unittest

import numpy as np

import one_hand
import learn_norm as norm
from learn_norm import Gate, Score, evaluate, fixed, miss_chance, replay
import train_norm as train


def enumerate_short(gate, start, q, ticks, warm):
    """Enumerate every cue and bill, even the final unobserved bill."""
    total, values = 0., np.zeros(len(Score._fields))
    n = ticks + warm
    for cues in product("RB", repeat=n):
        for bills in product((False, True), repeat=n):
            moves = list(replay(gate, start, cues, bills))
            if any(m.red != .5 for m in moves[:warm]):
                continue
            weight = 1.
            loss = 0.
            for i, (cue, miss, m) in enumerate(zip(cues, bills, moves)):
                target = .5 if i < warm else q
                blue = {.5: .5, .01: .9, .99: .1}[target]
                weight *= blue if cue == "B" else 1-blue
                k = m.red
                cost = sum(x*log(x/y) for x, y in ((k, target), (1-k, 1-target)) if x)
                bill = .05 + .9*cost/log(100)
                weight *= bill if miss else 1-bill
                if i >= warm:
                    loss += cost
            post = moves[warm:]
            hits = [m.red < .5 for m in post]
            delay = next((i for i in range(ticks-2) if all(hits[i:])), ticks)
            events = [m.event for m in post]
            resets = events.count("reset")
            holds = events.count("hold")
            row = (loss, holds, resets+events.count("release"), resets,
                   holds == ticks, any(hits), delay < ticks, delay)
            total += weight
            values += weight * np.array(row)
    return total, values/total


class LearnNormTests(unittest.TestCase):
    def test_complete_histories_and_delayed_change(self):
        g = Gate(4, 2, 3, 1)
        for start, q, warm in ((.5, .5, 0), (.5, .01, 0), (1, .01, 0),
                               (.99, .99, 0), (.5, .01, 2), (.5, .5, 2)):
            mass, expected = enumerate_short(g, start, q, 4, warm)
            reached, actual = evaluate(g, start, q, ticks=4, warm=warm)
            self.assertAlmostEqual(reached, mass)
            np.testing.assert_allclose(actual, expected, atol=1e-11)

    def test_meter(self):
        for k, q in product((0, .01, .5, .99, 1), (.01, .5, .99)):
            self.assertTrue(.05-1e-14 <= miss_chance(k, q) <= .95+1e-14)
            self.assertAlmostEqual(miss_chance(k, q), miss_chance(1-k, 1-q))
        self.assertAlmostEqual(miss_chance(.5, .5), .05)
        self.assertAlmostEqual(miss_chance(1, .01), .95)

    def test_bill_follows_its_action(self):
        g = Gate(7, 2, 5, 1)
        passes = list(replay(g, .5, "BBB", [False]*3))
        first_miss = list(replay(g, .5, "BBB", [True, False, False]))
        last_miss = list(replay(g, .5, "BBB", [False, False, True]))
        self.assertEqual(passes, last_miss)
        self.assertEqual(passes[0], first_miss[0])
        self.assertEqual(first_miss[1].event, "release")
        self.assertEqual(passes[1].red, .5)
        self.assertEqual(first_miss[1].red,
                         one_hand.step(one_hand.Policy("original"), norm.start_at(.5), "B").red)

    def test_three_blues(self):
        # For a 7/2 rule it takes two passes to stay at half past BBB.
        g = Gate(7, 2, 5, 1)
        for q in (.5, .01):
            _, s = evaluate(g, .5, q, 3, "BBB")
            self.assertAlmostEqual(s.kept, (1-miss_chance(.5, q))**2)
        for gate, random_bit in ((fixed(3, 2), None), (fixed(4, 2), None), (g, .12)):
            fair, blue = [evaluate(gate, .5, q, 3, "BBB", random_miss=random_bit)[1]
                          for q in (.5, .01)]
            self.assertEqual(fair.kept, blue.kept)

    def test_two_report_separation_bound(self):
        # Before leaving half, imagine drawing both bills there in advance.
        # Every deterministic exit event on BBB accepts a subset of four pairs.
        def masses(q):
            m = miss_chance(.5, q)
            return ((1-m)**2, m*(1-m), (1-m)*m, m**2)

        differences = [b-a for a, b in zip(masses(.5), masses(.01))]
        best = max(sum(d for d, accept in zip(differences, rule) if accept)
                   for rule in product((False, True), repeat=4))
        self.assertAlmostEqual(best, masses(.5)[0]-masses(.01)[0])
        for missed in (1, 2):
            gate = Gate(7, missed, 3, 1)
            fair, blue = [evaluate(gate, .5, q, 3, "BBB")[1] for q in (.5, .01)]
            self.assertAlmostEqual(fair.kept-blue.kept, best)

    def test_original_enumeration(self):
        for h, p in product((3, 6), (.5, .99, 1.)):
            old = one_hand.evaluate(one_hand.Policy("gate", threshold=h), p)
            for regime, q in (("steady", .99), ("switch", .01), ("even", .5)):
                if regime == "even" and p != .5:
                    continue
                prior = old[regime, "any"]
                _, result = evaluate(fixed(h, h), p, q)
                for name in ("cost", "holds", "releases", "resets", "any_blue",
                             "sustained", "delay"):
                    self.assertAlmostEqual(getattr(result, name), getattr(prior, name))
                if p == .5:
                    self.assertAlmostEqual(result.kept, prior.kept_half)

    def test_cap_and_never(self):
        for h in (1, 8, 9, 12, norm.NEVER):
            moves = list(replay(fixed(h, h), .5, "B"*12, [True]*12))
            first = next((i for i, m in enumerate(moves, 1) if m.red != .5), 13)
            self.assertEqual(first, h)
            self.assertLessEqual(max(abs(m.state.run) for m in moves), 11 if 8 < h < 13 else 7)
        self.assertEqual(evaluate(fixed(1, 1), .5, .01, warm=6), (0., None))

    def test_reflected_paths(self):
        gate = Gate(7, 2, 5, 1)
        cues = "BBBBBRRRRBBR"
        bills = [False, True, True, False]*3
        for p in (.5, .99, 1):
            left = replay(gate, p, cues, bills)
            right = replay(gate, 1-p, cues.translate(str.maketrans("RB", "BR")), bills)
            for a, b in zip(left, right):
                self.assertAlmostEqual(a.red+b.red, 1.)
                self.assertEqual(a.event, b.event)
                self.assertEqual(a.state.run, -b.state.run)

    def test_practice_is_scalar_replay(self):
        rng = np.random.default_rng(17)
        rules = np.stack([train.random_gates(rng, 5, f) for f in (True, False)])
        examples = train.batch([rng, rng], 24)
        history = []
        counts = train.play(rules, examples, history)
        starts, jobs, cues, coins = examples
        for seed, slot, run in product(range(2), range(5), range(24)):
            gate = Gate(*rules[seed, slot])
            state = norm.start_at(train.STARTS[starts[seed, run]])
            target = train.TARGETS[jobs[seed, run]]
            last = False
            for i, (actions, bills) in enumerate(history):
                move = norm.choose(gate, state, "RB"[cues[seed, i, run]], last)
                last = coins[seed, i, run] < miss_chance(move.red, target)
                self.assertEqual(actions[seed, slot, run], move.red)
                self.assertEqual(bills[seed, slot, run], last)
                state = move.state
        np.testing.assert_array_equal(counts, sum(b.sum(axis=2) for _, b in history))

    def test_tied_settings_survive_selection(self):
        rng = np.random.default_rng(123)
        parents = train.random_gates(rng, 4, False)
        offspring = train.vary(rng, parents, False)
        np.testing.assert_array_equal(offspring[:4], parents)
        np.testing.assert_array_equal(offspring[:, 0::2], offspring[:, 1::2])
        self.assertTrue(np.isin(offspring, norm.OPTIONS).all())


if __name__ == "__main__":
    unittest.main()
