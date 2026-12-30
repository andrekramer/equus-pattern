"""Cross-check the compiled trainer, scalar replays and long simulations."""

from itertools import product
from math import fsum
import unittest

import numpy as np

import evaluate_four_way as test
import four_way as gate
import price_four_way as price
import train_norm as old
from compare_four_way import comparisons, rows
from learn_norm import cost, miss_chance
from one_hand import Policy, initial, probability, step


class FourWay(unittest.TestCase):
    def test_retrained_baseline_uses_original_decisions(self):
        rng = np.random.default_rng(207)
        pool = gate.random_rules(rng, gate.settings("run"), 32).reshape(2, 16, 4)
        examples = old.batch([rng, rng], 93)
        reference = old.play(np.where(pool == 9, 13, pool), examples)
        np.testing.assert_array_equal(gate.play("run", pool, examples), reference)

    def test_three_independent_implementations(self):
        # Scorer looks up angles during training, performs live turns in the
        # long test and uses the original scalar hand for the price calculation.
        rng = np.random.default_rng(73)
        start, job, cues, coins = data = old.batch([rng], 18)
        for name in gate.FAMILIES:
            rule = tuple(int(v) for v in gate.random_rules(rng, gate.settings(name), 1)[0])
            batch = np.array(rule, dtype=np.int16)
            trace = []
            gate.play(name, batch[None, None, :], data, trace)
            for i, index in enumerate(start[0]):
                state = test.initial(old.STARTS[index], (1,))
                s = price.Memory(state.angle[0])
                target = old.TARGETS[job[0, i]]
                for j, (action, fast, slow, bill) in enumerate(trace):
                    cue, coin = cues[0, j, i], coins[0, j, i]
                    moved, event = price.move(name, rule, s, "RB"[cue])
                    k = probability(moved.angle)
                    s = price.report(name, moved, event, coin < miss_chance(k, target))
                    state, kl, held, released = test.tick(
                        name, batch, state, np.array([bool(cue)]), coin, target)
                    self.assertEqual((held[0], released[0]), (event == "hold", event == "release"))
                    self.assertAlmostEqual(kl[0], cost(k, target))
                    self.assertAlmostEqual(k, action[0, 0, i])
                    self.assertAlmostEqual(k, state.p[0])
                    self.assertEqual(s.fast, fast[0, 0, i])
                    self.assertEqual(s.fast, state.fast[0])
                    self.assertEqual(s.miss, bill[0, 0, i])
                    self.assertEqual(s.miss, state.miss[0])
                    if name in gate.SLOW:
                        self.assertEqual(s.slow, slow[0, 0, i])
                        self.assertEqual(s.slow, state.slow[0])

    def test_held_feedback_and_shared_surprise(self):
        blue = np.ones(2, dtype=bool)
        rule = np.array([7, 1, 5, 1, 1, 1])
        first = test.initial(.5, (2,))
        a = test.tick("balance", rule, first, blue, .2, .5)[0]
        b = test.tick("balance", rule, first, blue, .2, .01)[0]
        np.testing.assert_array_equal(a.p, b.p)
        self.assertTrue((a.slow == 1).all() and (b.slow == -1).all())
        second = test.tick("balance", rule, b, blue, .1, .01)
        self.assertTrue(second[3].all())
        self.assertTrue((second[0].slow == 0).all() and (second[0].fast == 0).all())
        self.assertAlmostEqual(second[0].p[0], old.tables()[2][old.tables()[0][0, 1, 1]])

    def test_reflection_and_caps(self):
        for name, rules in gate.winners():
            rule = rules.T[:, :, None]
            l = r = test.initial(.5, (len(rules), 3))
            for u, coin in test.draws(.5, 21, 25, 3):
                l = test.tick(name, rule, l, u < .4, coin, .01)[0]
                r = test.tick(name, rule, r, u >= .4, coin, .99)[0]
                np.testing.assert_allclose(l.p, 1-r.p, atol=1e-12)
                np.testing.assert_array_equal(l.fast, -r.fast)
                np.testing.assert_array_equal(l.slow, r.slow)
                self.assertTrue(np.all(abs(l.slow) <= 3))
                self.assertTrue(np.all(abs(l.fast) <= (63 if name in ("long", "fine") else 7)))

    def test_flat_references_against_original(self):
        for name in test.FLAT:
            parts = name.split("-")
            policy = Policy(parts[0], float(parts[1]) if len(parts) == 2 else 1.)
            s, t = initial(policy, .5), test.initial(.5, (1,))
            for cue in "BRBRBRRBRBBBB":
                a = step(policy, s, cue)
                s = a.state
                t = test.tick(name, None, t, np.array([cue == "B"]), .4, .5)[0]
                self.assertAlmostEqual(a.red, t.p[0])

    def test_continuation_against_complete_short_paths(self):
        rule = (4, 1, 6, 2, 1, 2)
        s = price.Memory(fast=-2, slow=2, miss=True)
        exact = price.continuation("balance", rule, .01, .9)
        for action in (False, True):
            forced = price.move("balance", rule, s, "B", action)
            total = mass = 0.
            for cues in product("RB", repeat=3):
                for bills in product((False, True), repeat=4):
                    w = .9**cues.count("B") * .1**cues.count("R")
                    moved, event = forced
                    charge = 0.
                    for t, miss in enumerate(bills):
                        k = probability(moved.angle)
                        charge += cost(k, .01)
                        chance = miss_chance(k, .01)
                        w *= chance if miss else 1-chance
                        if t < len(cues):
                            saved = price.report("balance", moved, event, miss)
                            moved, event = price.move("balance", rule, saved, cues[t])
                    total += w * charge
                    mass += w
            self.assertAlmostEqual(mass, 1.)
            self.assertAlmostEqual(exact(*forced, 4), total)

    def test_price_and_reach(self):
        # The worked Lean example's miss branch has weighted saving 1/8.
        cell = price.cell_price([(.125, .125, .25, .125, .25), (.375, 1.125, .375, .375, .375)])
        self.assertEqual(cell[4], .125)
        self.assertEqual(cell[5], .125)
        self.assertEqual(price.price("clock", (9, 9, 6, 2, 1, 2))[1][4], 0)
        rule = (9, 9, 6, 2, 0, 0)
        self.assertAlmostEqual(fsum(sum(w) for _, _, w in price.prefixes("balance", rule)), 1.)
        for row in rows("four-way-price.csv"):
            self.assertGreaterEqual(float(row["price"]), -1e-11)
            self.assertLessEqual(float(row["saved"]), float(row["price"])+1e-11)
            if row["family"].endswith("clock"):
                self.assertAlmostEqual(float(row["price"]), 0.)

    def test_saved_scores(self):
        self.assertEqual(len(list(comparisons())), 8)
        for row in rows():
            t = int(row["age"]) if row["phase"] == "quiet" else 12
            h, r, resets, updates, charged, kl = (float(row[k]) for k in
                ("holds", "releases", "resets", "updates", "charged", "cost"))
            self.assertAlmostEqual(charged, kl + .01*(h+r), places=6)
            self.assertLessEqual(resets, r)
            self.assertLessEqual(r, updates)
            if row["family"] != "hold":
                self.assertAlmostEqual(h + updates, t, places=6)
            self.assertTrue(0 <= float(row["delay"]) <= t)
            self.assertTrue(0 <= float(row["kept"]) <= 1)


if __name__ == "__main__":
    unittest.main()
