"""Cross-check the colour test against complete histories and closed forms."""

from itertools import product
from math import log, pi
import unittest

from escape import RULES, TICKS, evaluate, excess, initial, step, trace


class EscapeTest(unittest.TestCase):
    def test_endpoints_and_direction_of_cost(self):
        self.assertAlmostEqual(excess(1, 0.01), log(100))
        self.assertAlmostEqual(excess(0, 0.01), -log(0.99))
        self.assertEqual(excess(0.99, 0.99), 0)
        self.assertEqual(step("original", initial("original", 1), "B")[1], 1)
        self.assertEqual(step("original", initial("original", 0), "R")[1], 0)
        self.assertLess(step("softened", initial("softened", 1), "B")[1], 1)

    def test_bit_is_separate_from_detector(self):
        for rule, expected in (("bit", [1, 1, 1, 0]), ("latch", [1] * 4)):
            self.assertEqual([t.red for t in trace(rule, 0.99, "BBBB")], expected)
        self.assertEqual(step("bit", initial("bit", 0), "B")[0].value, pi / 2)

    def test_confirmation_in_both_directions(self):
        chosen = list(trace("confirm", 1, "BRBBRBRR"))
        duplicate = list(trace("duplicate", 1, "BRBBRBRR"))
        self.assertEqual([t.active for t in chosen], [0, 0, 0, 1, 1, 1, 1, 0])
        self.assertEqual([t.active for t in duplicate], [t.active for t in chosen])
        self.assertTrue(all(t.red == 1 for t in duplicate))
        self.assertFalse(any(t.moved for t in chosen + duplicate))
        self.assertEqual([t.red for t in chosen], [1 - t.active for t in chosen])

    def test_full_horizon_checks(self):
        n = TICKS
        latest = evaluate("latest", 1, 0.9, False, False)
        self.assertAlmostEqual(latest.any_blue, 1 - 0.9**n)
        self.assertAlmostEqual(latest.cost, -n * (0.9 * log(0.99) + 0.1 * log(0.01)))
        # No alarm under confirmation iff the cue string contains no BB.
        a, b = 1, 1
        for _ in range(2, n + 1):
            a, b = b, 0.9 * b + 0.09 * a
        self.assertAlmostEqual(evaluate("confirm", 1, 0.9, False, False).any_blue, 1 - b)
        for start in (0.99, 1):
            keep = evaluate("confirm", start, 0.9, True, False)
            copy = evaluate("duplicate", start, 0.9, True, False)
            self.assertEqual(keep.other_uses, copy.other_uses)
            saving = keep.other_uses * (excess(start, 0.01) - excess(0, 0.01))
            self.assertAlmostEqual(copy.cost - keep.cost, saving)

    def test_prefix_weights_against_whole_strings(self):
        n = 4
        for rule, start, switch, first in product(RULES, (0.99, 1), (False, True), (False, True)):
            q = 0.01 if switch else 0.99
            match = "B" if switch else "R"
            expected = [0.0] * 7
            for tail in product("RB", repeat=n - int(first)):
                cues = ("B" if first else "") + "".join(tail)
                m = tail.count(match)
                weight = 0.9**m * 0.1**(len(tail) - m)
                events = list(trace(rule, start, cues))
                first_hit = next((i for i, t in enumerate(events) if t.red < 0.5), n)
                row = (sum(excess(t.red, q) for t in events), first_hit < n, first_hit,
                       events[-1].red < 0.5, sum(t.moved for t in events),
                       sum(t.switched for t in events), sum(t.active for t in events))
                for i, value in enumerate(row):
                    expected[i] += weight * value
            actual = evaluate(rule, start, 0.9, switch, first, ticks=n)
            for x, y in zip(actual, expected):
                self.assertAlmostEqual(x, y, msg=(rule, start, switch, first))


if __name__ == "__main__":
    unittest.main()
