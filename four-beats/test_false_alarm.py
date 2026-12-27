"""Check fork timing, the one-off intervention and the held-out score."""
import csv
from pathlib import Path
import unittest

import numpy as np

import audit
import audit_false_alarm as analysis
import experiment as ex
import false_alarm as fa
import retention as rt
import switch as sw


class FalseAlarmTests(unittest.TestCase):
    def test_hold_keeps_actual_incumbent_and_best_other_parents(self):
        weights = np.zeros((2, rt.DIM))
        weights[:, [0, 4]] = 1.  # keep all possible sleepers, recall if possible
        pop = rt.Teams(29, weights)
        original = pop.p.copy()
        ranks = np.arange(rt.TEAMS, dtype=float)
        ranks[0] = -1
        other = ranks.copy()
        other[0] = rt.TEAMS - 1.5
        feedback = np.concatenate([ranks, other])
        pay, recalled = pop.play(ex.TRAIN, lambda y: feedback, hold=True)
        self.assertFalse(recalled.any())
        want = [0, 23, 22, 21, 20, 19]
        np.testing.assert_array_equal(pop.p[:, :6], original[:, want])
        np.testing.assert_array_equal(pay, [-1/rt.SCALE, other[0]/rt.SCALE])
        np.testing.assert_array_equal(pop.last[:, 0], pay)
        _, recalled = pop.play(ex.TRAIN, lambda y: np.zeros(len(y)), hold=True)
        self.assertFalse(recalled.any())
        _, recalled = pop.play(ex.TRAIN, lambda y: np.zeros(len(y)))
        self.assertTrue(recalled.all())

    def test_old_aba_reproduces_archived_counts(self):
        seed = 20000
        paths = fa.fork(seed, fa.rules(), (96, 96))
        with Path(__file__).with_name('retention-scores.csv').open() as src:
            saved = {int(r['fit']): r for r in csv.DictReader(src) if r['seed'] == str(seed)
                     and r['case'] == 'ABA' and r['phase'] == '3' and r['method'] == 'learned'}
        leaders, events = paths['learned', 'lasting']
        counts = fa.evaluate(leaders, fa.panel(seed))
        held, _ = paths['hold', 'lasting']
        before = fa.evaluate(held[:1], fa.panel(seed))
        for j, fit in enumerate(rt.FITS):
            row = saved[fit]
            self.assertEqual(counts[:, j, 0].sum(), int(row['early']))
            self.assertEqual(events[0, j, 0], int(row['wake']))
            self.assertEqual(before[0, j, 0], int(row['before']))
        # A steady run never receives the surprising A feedback.
        steady, _ = paths['learned', 'steady']
        walk = rt.walk(seed, fa.rules(), 'A'*96 + 'B'*(96 + fa.HORIZON))
        for step, (pop, _, _) in enumerate(walk):
            if step >= 192:
                np.testing.assert_array_equal(pop.p[:, 0], steady[step - 192])

    def test_disjoint_patterns_and_ceiling(self):
        a, b = [ex.TEST[:, sw.ORDERS[o]] for o in 'AB']
        self.assertTrue(np.all((a != b).sum(1) == 2))
        scores = (np.stack([a, b])[:, :, None] == ex.SIGNS).mean(axis=(0, 3))
        np.testing.assert_array_equal(scores.max(axis=1), .75)

    def test_direct_beat_replay_and_shared_first_selection(self):
        seed = 52
        paths = fa.fork(seed, fa.rules(), (12, 10))
        held = fa.panel(seed)
        for (method, future), (leaders, _) in paths.items():
            counts = fa.evaluate(leaders, held)
            if future == 'brief':
                np.testing.assert_array_equal(leaders[0], paths[method, 'lasting'][0][0])
            for i in [0, 1, fa.HORIZON-1]:
                choices = audit.stream('4', leaders[i, 0], held) < 0
                expected = [(choices == (held[:, sw.ORDERS[o]] > 0)).sum() for o in 'AB']
                np.testing.assert_array_equal(counts[i, 0], expected)

    def test_strict_preference_and_censoring(self):
        a = np.array([[2, 1], [2, 1], [1, 1], [2, 1], [2, 1], [2, 1]])
        b = np.array([[2, 1], [1, 2], [1, 2], [1, 2], [1, 2], [1, 2]])
        hit = analysis.distinguish({('x', 'lasting'): a, ('x', 'brief'): b}, 'x')
        np.testing.assert_array_equal(hit, [False, True, False, True, True, True])
        self.assertEqual(analysis.first_three(hit), 3)
        self.assertEqual(analysis.first_three(hit[:-1]), 5)


if __name__ == '__main__':
    unittest.main()
