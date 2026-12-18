"""Timing, information boundaries and paired replay checks for exploration."""
import unittest

import numpy as np

import explore as learn
import evaluate_explore as test
import reciprocal
import verify_explore as verify
import audit_explore as audit


class ExplorationTests(unittest.TestCase):
    def test_decide_without_a_prescribed_rate(self):
        w = np.zeros((2, 4, learn.DIM))
        w[:, 0, 0] = -1
        w[:, 1, 0] = 1
        w[:, 2, 0] = .01
        w[:, 2, -1] = -1
        w[:, 3, 0] = -1
        _, _, ask, changed, _ = learn.duet(1, w)
        self.assertFalse(ask[:, 0].any())
        self.assertTrue(ask[:, 1].all())
        # One request, wait for it to leave the window, then ask again.
        np.testing.assert_array_equal(np.flatnonzero(ask[0, 2]), np.arange(0, 192, 33))
        self.assertFalse((changed & ~ask).any())
        self.assertTrue((ask & ~changed).any())

    def test_old_experiment_recovered(self):
        for seed in (1, 7):
            schedule = np.stack([test.fixed(seed, rate) for rate in (0., .125)], axis=1)
            n, f, _, _, final = learn.duet(seed, np.zeros((2, 2, 6)), schedule)
            for i in (0, 1):
                x, y, a, b = reciprocal.train(seed, bool(i), 'inertial')
                np.testing.assert_array_equal(n[:, i].T, x)
                np.testing.assert_array_equal(f[::-1, i].T, y)
                np.testing.assert_array_equal(final[:, i], [a[0], b[0]])

    def test_private_scoring_and_untried_prompts(self):
        notes = np.array([[[0, 0, 0, 0, 0]], [[0, 1, 2, 3, 0]]])
        answers = notes[::-1, :, 1:].copy()
        answers[1, 0, 0] = 3
        np.testing.assert_allclose(learn.private_scores((notes, answers), 'live'), [[1], [.75]])
        np.testing.assert_allclose(learn.private_scores((notes, answers), 'equal'), [[.25], [.75]])

    def test_alternative_future_cannot_affect_earlier_forecasts(self):
        schedule = np.zeros((2, 2, learn.B), dtype=bool)
        schedule[0, 1, 42:] = True
        n, f, _, _, _ = learn.duet(2, np.zeros((2, 2, 6)), schedule)
        np.testing.assert_array_equal(n[:, 0, :43], n[:, 1, :43])
        np.testing.assert_array_equal(f[:, 0, :43], f[:, 1, :43])
        self.assertFalse(np.array_equal(n[:, 0], n[:, 1]))

    def test_each_lane_matches_original_listeners(self):
        w = np.random.default_rng(1).normal(size=(2, 6, learn.DIM))
        data = learn.duet(1, w)
        for i in range(6):
            reference = verify.replay(1, w[:, i])
            for actual, original in zip(data, reference):
                np.testing.assert_array_equal(actual[:, i], original)

    def test_request_budget_matched_separately(self):
        ask = np.zeros((2, learn.B), bool)
        ask[0, :3], ask[1, :27] = True, True
        shuffled = test.shuffle(5, ask)
        np.testing.assert_array_equal(shuffled.sum(axis=1), [3, 27])
        self.assertFalse(np.array_equal(shuffled, ask))
        data = learn.duet(5, np.zeros((2, 1, learn.DIM)), shuffled[:, None])
        row = next(test.pack(5, [('example', 0)], data))
        np.testing.assert_array_equal(verify.masks(row), shuffled)
        self.assertEqual(audit.trajectory(row)['full'], row['alice'] == row['bob'])

    def test_real_decisions_depend_on_history(self):
        weights = test.policies()['equal', 70000]
        notes, forecast, ask, changed, _ = verify.replay(80000, weights)
        self.assertTrue(ask[0, 34] and changed[0, 34])
        self.assertEqual(set(notes[0, 2:34]), {0, 2, 3})
        self.assertEqual(forecast[0, 33], notes[1, 34])
        np.testing.assert_array_equal(ask[0, 34:37], [True, True, False])


if __name__ == '__main__':
    unittest.main()
