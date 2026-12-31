"""Independent finite checks, information limits and replay for the two hosts."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import permutations, product
import math
import unittest

from compare_monty import PATH, blocks
from monty_hall import (HOSTS, QUESTIONS, READOUTS, ROUNDS, SEEDS, Hand, Trial, decisions,
                        display, errors, matches, point, reveal, select, study, train)


class TestDoors(unittest.TestCase):
    def test_host_constraints(self):
        for car, first in product(range(3), repeat=2):
            eligible = {d for d in range(3) if d != first}
            random = [reveal("random", first, car, coin) for coin in range(2)]
            informed = [reveal("informed", first, car, coin) for coin in range(2)]
            self.assertEqual(set(random), eligible)
            self.assertEqual(set(informed), eligible - {car})

    def test_exact_prices_from_full_displays(self):
        # Independent enumeration. Keep the opening and its old position even
        # in the erased record. The host coin has two equally likely faces.
        for host in HOSTS:
            full, masked = defaultdict(Counter), defaultdict(Counter)
            attempted = retained = 0
            for labels, first, car, coin, order in product(
                    permutations("ABC"), range(3), range(3), range(2), permutations(range(3))):
                attempted += 1
                eligible = [i for i in range(3) if i != first]
                opened = eligible[coin]
                if host == "informed" and opened == car:
                    opened = eligible[1-coin]
                if opened == car:
                    continue
                retained += 1
                v = display(labels, first, opened, order)
                full[v][labels[car]] += 1
                masked[v._replace(first=None)][labels[car]] += 1
            informed = host == "informed"
            self.assertEqual(F(retained, attempted), 1 if informed else F(2, 3))
            for v, counts in full.items():
                self.assertEqual(F(counts[v.first.mark], counts.total()),
                                 F(1, 3) if informed else F(1, 2))
            for counts in masked.values():
                self.assertEqual(len(counts), 2)
                self.assertEqual(len(set(counts.values())), 1)
            def wins(records):
                return F(sum(max(c.values()) for c in records.values()), retained)
            self.assertEqual(wins(full) - wins(masked), F(1, 6) if informed else 0)

    def test_same_display_opposite_touches(self):
        for marks, order, opened in product(permutations("ABC"), permutations(range(3)), range(3)):
            views = [display(marks, i, opened, order) for i in range(3) if i != opened]
            self.assertEqual(views[0]._replace(first=None), views[1]._replace(first=None))
            for tie in (0, 1):
                actions = []
                for view in views:
                    a, b = [matches(view, d) for d in view.closed]
                    self.assertFalse(a[3] or b[3])
                    action = point((2/3, 1/3), a[1], b[1], tie)
                    self.assertNotEqual(view.closed[action].mark, view.first.mark)
                    actions.append(action)
                    masked = view._replace(first=None)
                    l, r = [matches(masked, d) for d in masked.closed]
                    self.assertEqual(l[1:3], (False, False))
                    self.assertEqual(r[1:3], (False, False))
                    self.assertEqual(point((2/3, 1/3), l[1], r[1], tie), tie)
                self.assertNotEqual(*actions)

    def test_fresh_marks(self):
        seen = set()
        for view, _, prize in Trial(1, "random", "unit").play(200):
            closed = {x.mark for x in view.closed}
            marks = closed | {view.opening.mark}
            self.assertIn(prize, closed)
            self.assertIn(view.first.mark, closed)
            self.assertEqual(len(marks), 3)
            self.assertTrue(seen.isdisjoint(marks))
            seen.update(marks)


class TestSelection(unittest.TestCase):
    def test_chosen_door_only_and_angle(self):
        flags = (False, True, False, False, True)
        hands = train([(flags, 1)])
        self.assertEqual(sum(h.n for pair in hands for h in pair), 5)
        self.assertEqual(sum(h.n == 0 for pair in hands for h in pair), 4)
        self.assertEqual(hands[1][0].forecasts()[0], 0.5)
        win = hands[1][1]
        self.assertAlmostEqual(win.state.value, math.pi / 4 - 0.05 / math.sqrt(8))
        loss = Hand()
        loss.add(0)
        for p, q in zip(win.forecasts(), loss.forecasts()):
            self.assertAlmostEqual(p + q, 1)

    def test_hurdle_and_order(self):
        self.assertEqual(select([F(1, 4), F(2, 9), F(2, 9)]), 1)
        self.assertEqual(select([F(1, 4), F(6, 25)]), 0)
        self.assertEqual(select([0.02, 0, 0]), 0)

    def test_aggregates_match_individual_choices(self):
        plays = list(Trial(10, "random", "unit").play(231))
        pred = [[(0.55,), (0.8, 0.2), (0.5, 0.5), (0.1, 0.9), (0.4, 0.6)]]
        scores = decisions(plays, pred)[0]
        forecasts = [(matches(v, v.closed[t]), int(v.closed[t].mark == p))
                     for v, t, p in plays]
        mse = errors(forecasts, pred)[0]
        for i, pair in enumerate(pred[0]):
            direct = sum((pair[f[i]] - y)**2 for f, y in forecasts) / len(plays)
            self.assertAlmostEqual(mse[i], direct)
            for masked in (False, True):
                total = 0
                for v, tie, car in plays:
                    view = v._replace(first=None) if masked else v
                    a, b = [pair[matches(view, d)[i]] for d in view.closed]
                    chosen = tie if a == b else int(a < b)
                    total += int(view.closed[chosen].mark == car)
                self.assertEqual(scores[i][masked], total)

    def test_selection_is_frozen_before_testing(self):
        for host in HOSTS:
            sizes = dict.fromkeys(ROUNDS, 55)
            a, _ = study(21, host, sizes)
            b, _ = study(21, host, dict(sizes, forecast=123, decision=177))
            self.assertEqual([r[:9] for r in a], [r[:9] for r in b])

    def test_saved_rows_and_same_rank(self):
        with PATH.open(newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len(HOSTS)*len(SEEDS)*len(READOUTS)*len(QUESTIONS))
        for host in HOSTS:
            raw = blocks(rows, host, "raw")
            corrected = blocks(rows, host, "corrected")
            for q in QUESTIONS:
                for a, b in zip(raw[q], corrected[q]):
                    self.assertEqual((a["wins"], a["erased_wins"]), (b["wins"], b["erased_wins"]))
                    if q != "pool":
                        self.assertEqual(float(a["p_match"]) < float(a["p_mismatch"]),
                                         float(b["p_match"]) < float(b["p_mismatch"]))
            for label in READOUTS:
                data = blocks(rows, host, label)
                for m, p, o in zip(data["first_mark"], data["pool"], data["opening_mark"]):
                    self.assertEqual(m["erased_wins"], p["wins"])
                    self.assertEqual(o["practice_matches"], "0")
                    self.assertEqual(o["test_mse"], p["test_mse"])
                if host == "informed":
                    for m in data["first_mark"]:
                        self.assertLess(float(m["p_match"]), float(m["p_mismatch"]))


if __name__ == "__main__":
    unittest.main()
