"""Checks for discovery.py, including a separate enumeration of short strings."""

from itertools import product
from math import fsum
import unittest

from discovery import (LAST, Population, Rule, Summary, block, experiment, offspring,
                       proposals, red, reset_reserve, transition)
from escape import TICKS, evaluate, excess


def enumerate_short(start, protect):
    """Four cues and eight coin tosses from near blue, including losses and repairs."""
    total = [0.0] * len(Summary._fields)
    for cues in product("RB", repeat=4):
        weight = 0.9 ** cues.count("B") * 0.1 ** cues.count("R") / 256
        for coins in product((-1, 1), repeat=8):
            index, active = LAST, 1
            reserve, actions = [], []
            uses = 0
            for t, cue in enumerate(cues):
                if t and cue == cues[t - 1]:
                    active = int(cue == "B")
                if active or not protect:
                    for move in coins[2 * t:2 * t + 2]:
                        challenger = max(0, min(LAST, index + move))
                        p, c = red(start, index), red(start, challenger)
                        if (c < p if cue == "B" else c > p):
                            index = challenger
                reserve.append(red(start, index))
                actions.append(reserve[-1] if active else start)
                uses += active
            events = ([x == 0 for x in reserve], [x < 0.5 for x in reserve],
                      [x < 0.5 for x in actions])
            row = (sum(excess(k, 0.01) for k in actions), uses,
                   *(any(e) for e in events),
                   *(e.index(True) if any(e) else 4 for e in events),
                   *(e[-1] for e in events), all(events[0]), all(events[1]))
            for i, x in enumerate(row):
                total[i] += weight * x
    return total


class DiscoveryTest(unittest.TestCase):
    def test_earliest_local_discovery(self):
        self.assertEqual(red(1, LAST // 2), 0.5)
        self.assertEqual(red(1, LAST), 0)
        for n in (4, 5):
            _, s = block({Population(): 1}, 1, Rule(), True, 0.9, ticks=n)
            # Confirmation uses the first tick. Then eight upward steps are needed.
            self.assertAlmostEqual(s.ever_zero, 0 if n == 4 else 0.9**5 / 2**8)

    def test_against_complete_short_strings(self):
        for start, guard in product((1, 0.99), (True, False)):
            init = {Population(LAST, active=1): 1.0}
            _, summary = block(init, start, Rule(protect=guard), True, 0.9, ticks=4)
            for got, want in zip(summary, enumerate_short(start, guard)):
                self.assertAlmostEqual(got, want, places=10)

    def test_matches_earlier_experiment(self):
        for start, supplied, blue in product((1, 0.99), (False, True), (False, True)):
            base = evaluate("confirm" if supplied else "duplicate", start, 0.9, blue, False)
            init = {Population(LAST if supplied else 0): 1.0}
            _, s = block(init, start, Rule(0), blue, 0.9)
            for x, y in zip((s.cost, s.ever_acted, s.wait_action, s.end_action, s.second_uses),
                            (base.cost, base.any_blue, base.wait, base.last_blue, base.other_uses)):
                self.assertAlmostEqual(x, y, places=11)

    def test_protection_and_pending(self):
        hand = Population(LAST, 1, active=1)
        pending = hand._replace(pending=True)
        self.assertEqual(dict(transition(hand, "R", Rule()))[pending], 1 / 4)
        self.assertEqual(dict(transition(hand, "R", Rule(inertia=True)))[pending], 9 / 16)
        self.assertEqual(transition(hand, "R", Rule(hold_pending=True)), ((pending, 1.0),))
        self.assertEqual(transition(pending, "R", Rule()), ((Population(LAST, 1), 1.0),))
        _, exposed = block({hand: 1.0}, 1, Rule(protect=False), False, 0.9)
        self.assertAlmostEqual(exposed.kept_zero, (0.1 + 0.9 / 4)**TICKS, places=14)

    def test_trial_law_and_reset(self):
        self.assertEqual(list(proposals(4, -1, Rule(inertia=True))),
                         [(5, 1, 0.25), (3, -1, 0.75)])
        rule = Rule(1, fresh=True, inertia=True)
        # Only a fresh draw can jump from 0 to LAST. It has no inherited sign.
        children = dict(offspring(0, 1, "B", rule))
        self.assertAlmostEqual(children[LAST, 0], 0.2 / (LAST + 1))
        self.assertAlmostEqual(fsum(children.values()), 1)
        old = {Population(6, 1, 1, True): 0.3, Population(1, -1, 1, True): 0.7}
        self.assertEqual(reset_reserve(old), {Population(0, 0, 1, True): 1.0})

    def test_intervention_changes_only_gap_protection(self):
        guarded = dict(experiment(1, 0.9, "protected", Rule()))
        exposed = dict(experiment(1, 0.9, "open_gap", Rule()))
        self.assertEqual(guarded["first"], exposed["first"])
        for g in (guarded, exposed):
            self.assertAlmostEqual(g["gap"].end_majority, g["frozen"].end_majority)
            self.assertAlmostEqual(g["gap"].end_zero, g["frozen"].kept_zero)
        for x, y in zip(guarded["reset"], exposed["reset"]):
            self.assertAlmostEqual(x, y, places=12)
        for name in guarded:
            self.assertAlmostEqual(guarded[name].second_uses, exposed[name].second_uses)


if __name__ == "__main__":
    unittest.main()
