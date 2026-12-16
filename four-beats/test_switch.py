"""Checks for the surprise order experiment. No test angles enter training."""
import unittest

import numpy as np

import experiment as ex
import switch as sw


class SwitchTests(unittest.TestCase):
    def test_partner_scores_the_requested_permutation(self):
        x = np.array([[1., -2., -3., 4.], [1., 2., -3., 4.]])
        # Same gestures and replies, different payoffs. Enter only when negative.
        y = np.stack((-x, -x[:, [2, 3, 0, 1]], np.zeros_like(x)))
        np.testing.assert_array_equal(sw.partner(x, 'A')(y), [5, -1, 0])
        np.testing.assert_array_equal(sw.partner(x, 'B')(y), [-1, 5, 0])

    def test_exact_realizations_are_available_to_four(self):
        unit = np.ones(4)
        for order, turns, gain in [('A', [45, 135, 45, 135], 1.),
                                   ('B', [45, 135, 90, 90], .5)]:
            p = np.r_[np.radians(turns), unit]
            y = sw.response('4', p[None])[0]
            np.testing.assert_allclose(y, -gain*np.eye(4)[:, sw.ORDERS[order]], atol=1e-14)

    def test_delay_six_is_causal(self):
        x = np.array([.2, .7, -.9, .4])
        taps = np.array([.9, .1, .3, .8, .7, -.2])
        y = x @ sw.response('delay6', taps[None])[0]
        np.testing.assert_allclose(y, np.convolve(x, taps)[3:7], atol=1e-14)
        taps = np.array([0., -1., 0., 0., 0., -1.])
        np.testing.assert_array_equal(x @ sw.response('delay6', taps[None])[0],
                                      -x[[2, 3, 0, 1]])

    def test_first_block_matches_original_and_keeps_going(self):
        for method in ('inertial', 'plain'):
            old = ex.learn(1, '2', 'payoff', method)
            a, b, back = sw.train(1, '2', 'cool', method, 'ABA')
            for g, p in old.items():
                np.testing.assert_array_equal(a[3][g-1], p)
            np.testing.assert_array_equal(b[2], old[ex.GENERATIONS])
            np.testing.assert_array_equal(back[2], b[3][-1])

    def test_no_advance_warning_or_archive_aliasing(self):
        for schedule in ('mixed', 'archive'):
            args = (2, '4', schedule, 'inertial')
            change = sw.train(*args, 'ABA')
            stay = sw.train(*args, 'AAA')
            np.testing.assert_array_equal(change[0][3], stay[0][3])
            np.testing.assert_array_equal(change[1][2], stay[1][2])
            for i, (_, _, _, leaders, survivors, saved) in enumerate(change):
                self.assertEqual(len(survivors), ex.KEEP)
                self.assertEqual(len(saved), ex.KEEP if schedule == 'archive' else 0)
                past = np.concatenate([phase[3] for phase in change[:i+1]])
                for p in saved:
                    self.assertTrue(np.any(np.all(past == p, axis=1)))

    def test_matched_budget_and_repeatability(self):
        for schedule in ('cool', 'mixed', 'archive'):
            pop = sw.Population(3, '4', schedule, 'plain')
            calls = []
            def reward(y):
                calls.append(y.shape)
                return np.zeros(ex.SIZE)
            for _ in range(3*sw.LENGTH):
                pop.play(ex.TRAIN, reward)
            self.assertEqual(calls, [(ex.SIZE, 8, 4)] * (3*sw.LENGTH))
        args = (1, '4', 'archive', 'plain', 'ABA')
        one = list(sw.evaluate(*args, sw.train(*args)))
        self.assertEqual(one, list(sw.evaluate(*args, sw.train(*args))))
        for row in one:
            self.assertEqual(row['g96'] + row['missed'] + row['interrupted'], sw.BEAT_COUNT)

    def test_recovery_requires_three_in_a_row(self):
        counts = np.zeros(sw.LENGTH, int)
        counts[:2] = sw.BEAT_COUNT
        self.assertEqual(sw.first_sustained(counts), sw.LENGTH + 1)
        counts[9:12] = sw.BEAT_COUNT
        self.assertEqual(sw.first_sustained(counts), 10)


if __name__ == '__main__':
    unittest.main()
