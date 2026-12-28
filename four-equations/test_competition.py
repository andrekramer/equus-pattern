"""Independent histories and controls for the three-response experiment."""

from collections import defaultdict
from itertools import permutations, product
from math import fsum, log, sqrt
import unittest

from competition import (LAST, MID, POLE, RED, State, block, floor, future, in_band,
                         oracle, probe, readings, stored, train, transition, unlabel)
from escape import excess
from plot_competition import checkpoint, replay
import roles


def enumerate_paths(angles, targets):
    """Keep slot labels and branch explicitly on every trial and tied vote."""
    law = defaultdict(float)

    def visit(hands, active, pending, rest, weight):
        if not rest:
            law[unlabel(State(hands, active, pending))] += weight
            return
        for cue, pole in POLE.items():
            # On the live grid, closeness to any of the three cues is ordered
            # the same by angle distance as by probability distance.
            distance = [abs(j - pole) for j in hands]
            best = [i for i, d in enumerate(distance) if d == min(distance)]
            if active in best:
                best = [active]
            elif pending in best:
                best = [pending]
            for vote in best:
                leader = vote if pending == vote else active
                waiting = -1 if leader == vote else vote
                for steps in product((-1, 1), repeat=2):
                    child = list(hands)
                    for step in steps:
                        j = child[leader]
                        trial = max(0, min(LAST, j + step))
                        if abs(trial - pole) < abs(j - pole):
                            child[leader] = trial
                    w = (0.9 if cue == rest[0] else 0.05) / (4 * len(best))
                    visit(tuple(child), leader, waiting, rest[1:], weight * w)

    for first in range(len(angles)):
        visit(angles, first, -1, targets, 1 / len(angles))
    return law


class CompetitionTest(unittest.TestCase):
    def test_short_histories_and_unlabelled_merging(self):
        for angles in ((MID, MID), (0, LAST, LAST)):
            actual = defaultdict(float)
            for a in range(len(angles)):
                actual[unlabel(State(angles, a))] += 1 / len(angles)
            for c in "BRE":
                actual = block(actual, readings(c, "three", 0.9), ticks=1)
            expected = enumerate_paths(angles, "BRE")
            self.assertEqual(actual.keys(), expected.keys())
            for s in expected:
                self.assertAlmostEqual(actual[s], expected[s], places=12)

    def test_binary_transitions_match_previous_rule(self):
        for angles in product(range(LAST + 1), repeat=2):
            for active, pending, cue in product((0, 1), (False, True), "BR"):
                pair = roles.Pair(angles, active, pending)
                old = defaultdict(float)
                for p, w in roles.transition(pair, cue, "compete", False):
                    old[State(p.angles, p.active, 1 - p.active if p.pending else -1)] += w
                s = State(angles, active, 1 - active if pending else -1)
                self.assertEqual(dict(transition(s, cue, "live")), old)

    def test_reflection_and_slot_permutations(self):
        def transform(s):
            return State(tuple(LAST - s.angles[i] for i in order), order.index(s.active),
                         -1 if s.pending == -1 else order.index(s.pending))

        for order in permutations(range(3)):
            for angles in ((0, 8, 8), (1, 6, 3), (4, 4, 4), (8, 1, 7)):
                for p, cue in product((-1, 1, 2), POLE):
                    s = State(angles, 0, p)
                    opposite = {"R": "B", "B": "R", "E": "E"}[cue]
                    self.assertEqual({transform(q): w for q, w in transition(s, cue, "live")},
                                     dict(transition(transform(s), opposite, "live")))

    def test_band_boundaries_and_colour_control(self):
        for j, k in enumerate(RED):
            self.assertEqual(stored((j,)), {c for c in POLE if in_band(k, c)})
            self.assertEqual(len(stored((j,))), int(j not in (2, 6)))
        for c in POLE:
            channel = dict(readings(c, "colours", 0.9))
            self.assertEqual(set(channel), set("BR"))
            self.assertAlmostEqual(channel["B"], {"B": 0.925, "E": 0.5, "R": 0.075}[c])

    def test_paired_futures_and_computed_mean(self):
        # Even though every target is in the population, no frozen pair has all three.
        law = {State((0, LAST)): 0.5, State((MID, MID)): 0.5}
        frozen = probe(law, "three", 1.0, "frozen", ticks=2)
        mean = probe(law, "three", 1.0, "mean", ticks=2)
        for c in POLE:
            self.assertEqual(frozen[c][1:], (0.5, 0))
            self.assertEqual(mean[c][2], 0.5)
        self.assertEqual(mean["E"][1], 1)
        self.assertEqual(probe(law, "original", 0.9, "mean"),
                         probe(law, "original", 0.9, "frozen"))

    def test_probe_cost_includes_the_first_decision(self):
        # With two perfect cues it takes one wrong decision to switch.
        s = State((0, LAST))
        for c, mode, j in (("E", "mean", MID), ("B", "frozen", LAST)):
            cost, hit = future(s, c, readings(c, "three", 1), mode, 2)
            self.assertEqual(hit, 1)
            self.assertAlmostEqual(cost, (oracle((0,), c) + oracle((j,), c)) / roles.TICKS)

    def test_replay_matches_conditional_population(self):
        both = checkpoint()
        _, rates = train(2, "BRE", "three", 0.9)
        original = list(replay(both, None))
        self.assertEqual(len(original), roles.TICKS + 1)
        self.assertAlmostEqual(original[-1]["BR"], rates.old_only)
        self.assertAlmostEqual(original[-1]["BE"], rates.first_new)
        self.assertAlmostEqual(original[-1]["RE"], rates.second_new)
        for active in "BR":
            series = list(replay(both, active))
            self.assertEqual(series[0], original[0])
            self.assertGreater(series[-1]["BE" if active == "R" else "RE"], 0.5)

    def test_shared_probability_and_grid_minimum(self):
        p = 0.01
        gain = sqrt(p * (1 - p))
        bound = -4 * log((1 + 2 * gain) / 2)
        share = sqrt(p) / (sqrt(p) + sqrt(1 - p))
        for k in (*RED, share):
            cost = 4 * (excess(k, p) + excess(k, 0.5))
            self.assertAlmostEqual(cost, bound + 8 * excess(k, share))
        best, pair = floor(2)
        self.assertIn(pair, ((0, 6), (2, 8)))
        self.assertGreater(best, bound)
        self.assertAlmostEqual(best, fsum(oracle((0, 6), c) for c in POLE) / 3)

    def test_conditional_retention_and_frozen_bounds(self):
        for n in (2, 3):
            law, scores = train(n, "BRE", "three", 0.9)
            self.assertAlmostEqual(fsum(scores[1:]), 1)
            self.assertAlmostEqual(fsum(law.values()), 1)
            frozen = probe(law, "three", 0.9, "frozen")
            best = []
            for c in POLE:
                best.append(fsum(w * oracle(s.angles, c) for s, w in law.items()))
                self.assertLessEqual(best[-1], frozen[c][0] + 1e-12)
                present = fsum(w for s, w in law.items() if c in stored(s.angles))
                self.assertLessEqual(frozen[c][1], present + 1e-12)
            self.assertLessEqual(floor(n)[0], fsum(best) / 3)
            if n == 2:
                self.assertEqual(scores.all_three, 0)
                self.assertEqual(frozen["B"][2], 0)


if __name__ == "__main__":
    unittest.main()
