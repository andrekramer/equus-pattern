"""Independent checks for the discount experiment and the rare-event calculation."""

from itertools import product
import unittest

import numpy as np

import discount_exact as exact
import evaluate_discount as study
import evaluate_four_way as bench
import four_way as gate
from learn_norm import cost, miss_chance
from one_hand import probability
from price_four_way import Memory, move
import train_discount as practice
import train_norm as old


class Discount(unittest.TestCase):
    def test_laws_share_world_and_only_swap_once(self):
        def rng():
            return np.random.default_rng(712)
        n = 32000
        start, original, colours, coins = old.sample(rng(), n)
        previous = np.zeros(n, dtype=bool)
        for law in practice.LAWS:
            s, jobs, cues, bills = practice.sample(rng(), n, law)
            np.testing.assert_array_equal(s, start)
            np.testing.assert_array_equal(bills, coins)
            np.testing.assert_array_equal(jobs[0], original)
            if law == "0":
                np.testing.assert_array_equal(cues, colours)
            swap = jobs[-1] != original
            edges = (jobs[1:] != jobs[:-1])
            np.testing.assert_array_equal(edges.sum(axis=0), swap)
            self.assertFalse(edges[:2].any() or edges[8:].any())
            if law == "balanced":
                self.assertAlmostEqual(swap.mean(), .5, delta=.012)
                aligned = (jobs == (start != 0)).mean(axis=1)
                np.testing.assert_allclose(aligned, .75, atol=.012)
            else:
                self.assertFalse(np.any(previous & ~swap))
                self.assertAlmostEqual(swap.mean(), int(law)/100, delta=.012)
                previous = swap

    def test_discount_order_and_memory(self):
        for score, passed, missed in product(range(-3, 4), range(3), range(3)):
            for miss in (False, True):
                update = gate.credit("balance", score, True, np.array(miss), (passed, missed))
                self.assertEqual(update, max(-3, min(3, min(round(.8*score), (passed, missed)[miss])
                                                    + (1-2*miss))))
                if passed == missed == 2:
                    self.assertEqual(update, gate.credit("balance", score, True, np.array(miss)))
                self.assertEqual(gate.credit("balance", score, False, np.array(miss),
                                             (passed, missed)), 0)

    def test_no_change_matches_original_simulator(self):
        seeds = [830070, 830071]
        for name in ("run", "both"):
            rules = gate.random_rules(np.random.default_rng(53), gate.settings(name), 6)
            pool = rules.reshape(2, 3, -1)
            examples = practice.batch([np.random.default_rng(s) for s in seeds], 64, "0")
            fixed = examples[0], examples[1][:, 0], *examples[2:]
            original = gate.play(name, pool, fixed)
            np.testing.assert_array_equal(original, gate.play(name, pool, examples))
            if name == "both":
                for n in (1, 2):
                    unchanged = np.concatenate((pool, np.full((2, 3, n), 2)), axis=-1)
                    np.testing.assert_array_equal(original, gate.play(name, unchanged, examples))

    def test_scalar_training_and_fork_agree(self):
        # Compare the original scalar R-rule, indexed training and live vector
        # arithmetic on the same changing jobs, including hidden boundaries.
        rng = np.random.default_rng(173)
        examples = practice.batch([rng], 24, "75")
        start, jobs, cues, coins = examples
        for name in ("balance", "both"):
            for cap in product(range(3), repeat=2):
                rule = (5, 2, 6, 1, 1, 2, *cap)
                trace = []
                batch = np.array(rule, dtype=np.int16)
                table = np.array([[cost(p, q) for q in old.TARGETS] for p in old.tables()[2]])
                score = gate.play(name, batch[None, None, :], examples, trace, table)
                expected = 0.
                for i, origin in enumerate(start[0]):
                    live = bench.initial(old.STARTS[origin], (1,))
                    s = Memory(live.angle[0])
                    for j, (action, fast, slow, last) in enumerate(trace):
                        cue, coin = cues[0, j, i], coins[0, j, i]
                        target = old.TARGETS[jobs[0, j, i]]
                        moved, event = move(name, rule, s, "RB"[cue])
                        k = probability(moved.angle)
                        expected += cost(k, target)
                        s = exact.bill(rule, moved, event, coin < miss_chance(k, target))
                        live = bench.tick(name, batch, live, np.array([bool(cue)]), coin, target)[0]
                        self.assertAlmostEqual(action[0, 0, i], k)
                        self.assertAlmostEqual(live.p[0], k)
                        for value, vector, actual in zip((fast, slow, last), live[2:], s[1:]):
                            self.assertEqual(value[0, 0, i], actual)
                            self.assertEqual(vector[0], actual)
                self.assertAlmostEqual(score[0, 0], expected)

    def test_probe_holds_thresholds_and_last_bill_fixed(self):
        rules = np.array([[6, 2, 4, 1, 1, 1, 2, 0],
                          [6, 2, 4, 1, 1, 1, 2, 2],
                          [1, 2, 4, 1, 1, 1, 2, 0]])
        probe = study.probe("run", rules)
        self.assertEqual(probe["reach"].tolist(), [True, True, False])
        self.assertEqual(probe["extra"].tolist(), [True, False, False])
        np.testing.assert_array_equal(study.tie(rules)[:, :7], rules[:, :7])

    def test_survival_and_continuation_against_enumeration(self):
        a, b = (4, 1, 6, 3, 1, 1, 2, 0), (3, 2, 7, 1, 1, 2, 1, 2)
        law = exact.joint("balance", a, b, 4)
        total = 0.
        for cues in product("RB", repeat=4):
            for bills in product((False, True), repeat=4):
                weight = .5**4 * .05**sum(bills) * .95**(4-sum(bills))
                for rule in (a, b):
                    state = Memory()
                    for cue, miss in zip(cues, bills):
                        moved, event = move("balance", rule, state, cue)
                        if event != "hold":
                            weight = 0.
                            break
                        state = exact.bill(rule, moved, event, miss)
                total += weight
        self.assertAlmostEqual(sum(law.values()), total)
        start = next(iter(law))[0]
        for q in (.5, .01):
            expected = 0.
            blue = .5 if q == .5 else .9
            for suffix in product("RB", repeat=3):
                for bills in product((False, True), repeat=4):
                    weight = blue**suffix.count("B") * (1-blue)**suffix.count("R")
                    state, kept, tail = start, True, 0
                    for cue, miss in zip(("B", *suffix), bills):
                        moved, event = move("balance", a, state, cue)
                        kept &= event == "hold"
                        p = probability(moved.angle)
                        tail = tail+1 if p < .5 else 0
                        m = miss_chance(p, q)
                        weight *= m if miss else 1-m
                        state = exact.bill(a, moved, event, miss)
                    expected += weight * (kept if q == .5 else 4-(tail if tail >= 3 else 0))
            self.assertAlmostEqual(exact.continuation("balance", a, q, 4)(start, 4, 0), expected)


if __name__ == "__main__":
    unittest.main()
