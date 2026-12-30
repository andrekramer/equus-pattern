"""Independent checks on the one-hand rules, sensor weights and matches."""

from itertools import product
from math import exp, log, pi
from pathlib import Path
import sys
import unittest

from match_one_hand import frontier, match, points
from one_hand import (FLAT, THRESHOLDS, Policy, Score, State, evaluate,
                      initial, step, trace)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "four-equations"))
import escape


class OneHandTest(unittest.TestCase):
    def test_shared_prefix_and_reset_timing(self):
        gate = Policy("gate")
        isolated = list(trace(gate, .99, "BR" + "R"*10))
        lasting = list(trace(gate, .99, "B"*12))
        self.assertEqual(isolated[0], lasting[0])
        self.assertEqual(isolated[1].state.run, 0)
        self.assertTrue(all(m.event == "hold" for m in isolated))
        self.assertEqual([m.event for m in lasting[:6]],
                         ["hold", "hold", "reset", "update", "update", "hold"])
        first = step(Policy("original"), initial(gate, .5), "B")
        self.assertEqual(lasting[2].state, first.state)
        self.assertEqual(lasting[2:], list(trace(gate, 1, "B"*12))[2:])
        self.assertTrue(all(m.red == 1 for m in trace(Policy("no_reset"), 1, "B"*12)))
        self.assertEqual([m.red < .5 for m in trace(Policy("no_reset"), .99, "B"*8)],
                         [False]*7 + [True])
        self.assertEqual(initial(Policy("commit"), .99), State(0))
        self.assertEqual(list(trace(Policy("commit"), .99, "BBBBB"))[-1].red, 0)

    def test_half_counts_both_colours_and_symmetry(self):
        gate = Policy("gate")
        events = list(trace(gate, .5, "BBRRR"))
        self.assertEqual([m.state.run for m in events], [-1, -2, 1, 2, 0])
        self.assertEqual(events[-1].event, "release")
        self.assertGreater(events[-1].red, .5)
        self.assertEqual(step(Policy("free_half"), State(pi/4), "B").event, "update")
        for h, start in product(THRESHOLDS, (.5, .99, 1)):
            policy = Policy("gate", threshold=h)
            path = "BBBBBBRBRRRRRRBB"
            mirror = path.translate(str.maketrans("RB", "BR"))
            for x, y in zip(trace(policy, start, path), trace(policy, 1-start, mirror)):
                self.assertAlmostEqual(x.red + y.red, 1)
                self.assertEqual(x.state.run, -y.state.run)
                self.assertLess(abs(x.state.run), h)
                self.assertEqual(x.event, y.event)

    def test_old_scores(self):
        for policy, old in [(Policy("original"), "original"),
                            (Policy("soft01"), "softened"),
                            (Policy("average", .25), "average")]:
            for start in (.99, 1):
                for (regime, first), s in evaluate(policy, start).items():
                    prior = escape.evaluate(old, start, .9, regime == "switch", first == "B")
                    for field in ("cost", "any_blue", "wait", "last_blue"):
                        self.assertAlmostEqual(getattr(s, field), getattr(prior, field))

    def test_enumerate_whole_strings(self):
        # Score whole strings separately, including relapses and short final runs.
        n = 6
        for policy, start in [(Policy("gate", threshold=2), .99),
                              (Policy("commit"), .99), (Policy("flip"), 1),
                              (Policy("gate"), .5), (Policy("average", .5), 1)]:
            for (regime, first), result in evaluate(policy, start, n).items():
                q, blue = {"steady": (.99, .1), "switch": (.01, .9), "even": (.5, .5)}[regime]
                expected = [0.] * len(Score._fields)
                lead = "B" if first == "B" else ""
                for tail in product("RB", repeat=n-len(lead)):
                    weight = blue**tail.count("B") * (1-blue)**tail.count("R")
                    moves = list(trace(policy, start, lead + "".join(tail)))
                    hits = [m.red < .5 for m in moves]
                    wait = hits.index(True) if any(hits) else n
                    delay = next((i for i in range(n-2) if all(hits[i:])), n)
                    events = [m.event for m in moves]
                    cost = sum(escape.excess(m.red, q) for m in moves)
                    c = int(policy.rule == "commit") + sum(m.committed for m in moves)
                    resets = events.count("reset")
                    releases = resets + events.count("release")
                    row = (cost, any(hits), wait, hits[-1], delay < n, delay,
                           all(m.red == .5 for m in moves), events.count("hold"), releases,
                           resets, c, events.count("flip"), events.count("update")+releases)
                    for i, x in enumerate(row):
                        expected[i] += weight*x
                for x, y in zip(result, expected):
                    self.assertAlmostEqual(x, y, msg=(policy, regime, first))
                self.assertAlmostEqual(result.charged() - result.cost,
                                       .01 * sum(expected[i] for i in (7, 8, 10, 11)))

    def test_run_probabilities(self):
        # First alarm iff BBB occurs. A fair hand stays put iff neither triple occurs.
        all_strings = ["".join(s) for s in product("RB", repeat=12)]
        alarms = [s for s in all_strings if s.startswith("B") and "BBB" in s]
        expected = sum(.1**(s.count("B")-1)*.9**s.count("R") for s in alarms)
        actual = evaluate(Policy("gate"), .99)["steady", "B"]
        self.assertAlmostEqual(actual.any_blue, expected)
        self.assertGreater(actual.resets, actual.any_blue)
        fair = [s for s in all_strings if "BBB" not in s and "RRR" not in s]
        self.assertEqual(len(fair), 466)
        score = evaluate(Policy("gate"), .5)["even", "any"]
        self.assertEqual(score.kept_half, len(fair)/4096)

    def test_bayes_minimises_posterior_control_cost(self):
        for cues in ["B", "BB", "BBB", "BRBRB", "RRR"]:
            r = .99 * .1**cues.count("B") * .9**cues.count("R")
            b = .01 * .9**cues.count("B") * .1**cues.count("R")
            k = list(trace(Policy("bayes"), 1, cues))[-1].red
            self.assertAlmostEqual(k/(1-k), exp((r-b)/(r+b)*log(99)))
            def cost(p):
                return r*escape.excess(p, .99) + b*escape.excess(p, .01)
            self.assertLess(cost(k), cost(k-.001))
            self.assertLess(cost(k), cost(k+.001))

    def test_matches_have_supporting_lines(self):
        # Every candidate lies on or above the line through the chosen pair.
        # Thus no lottery can beat this value at the same or lower budget.
        for _, rules in points():
            flat = [p for name, p in rules.items() if name.split("-")[0] in FLAT]
            self.assertEqual(len(flat), 501)
            for x, y in (("alarm", "delay"), ("delay", "alarm"),
                         ("alarm", "switch_cost"), ("steady_cost", "switch_cost"),
                         ("steady_cost", "delay")):
                hull = frontier(flat, x, y)
                for h in THRESHOLDS:
                    limit = getattr(rules[f"gate-{h}"], x)
                    chosen = match(hull, x, limit)
                    if chosen is None:
                        self.assertTrue(all(getattr(p, x) > limit for p in flat))
                        continue
                    a, b, w = chosen
                    self.assertTrue(0 <= w <= 1)
                    ax, bx = getattr(a, x), getattr(b, x)
                    ay, by = getattr(a, y), getattr(b, y)
                    self.assertLessEqual(ax*(1-w) + bx*w, limit+1e-12)
                    if a != b:
                        self.assertAlmostEqual(ax*(1-w) + bx*w, limit)
                        slope = (by-ay)/(bx-ax)
                        self.assertLessEqual(slope, 0)
                        for p in flat:
                            self.assertGreaterEqual(getattr(p, y) + 1e-8,
                                                    ay + slope*(getattr(p, x)-ax))
                    elif ax < limit:
                        self.assertEqual(ay, min(getattr(p, y) for p in flat))


if __name__ == "__main__":
    unittest.main()
