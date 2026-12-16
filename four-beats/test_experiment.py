"""Run with python3 -m unittest discover -s four-beats from the project root."""

import itertools
import unittest

import numpy as np

import experiment as ex


class FourBeatsTests(unittest.TestCase):
    def test_unseen_patterns_and_their_sign_reversals(self):
        train = set(map(tuple, ex.TRAIN))
        test = set(map(tuple, ex.TEST))
        self.assertEqual(len(train), 8)
        self.assertEqual(len(test), 8)
        self.assertFalse(train & test)
        self.assertFalse(train & set(map(tuple, -ex.TEST)))

    def test_basis_batch_matches_playing_each_note(self):
        # Arbitrary rates, real inputs, same injection and readout as the WIP.
        rng = np.random.default_rng(76)
        cues = rng.normal(size=(21, 4))
        p = rng.uniform(*ex.layout('2')[:2], size=(5, 4))
        for probe in [None, 'erase', 'swap', 'freeze']:
            actual = ex.listen_rotors(p, cues, probe)
            np.testing.assert_allclose(cues @ ex.response('2', p, probe), actual, atol=1e-14)
        # A single impulse gives the mean of the independently decaying cosines.
        for lag, value in enumerate(ex.response('2', p)[:, 0].T, start=4):
            expected = np.mean(p[:, 2:]**lag * np.cos(lag * p[:, :2]), axis=1)
            np.testing.assert_allclose(value, expected, atol=1e-14)

    def test_reference_and_choice(self):
        y = np.arange(-20, 21) / 7
        p = (1-y)**2 / (2*(1+y**2))
        np.testing.assert_array_equal(y < 0, p > .5)
        x = np.array([[1., -.2, 1., -.8]])
        replies = np.array([[[-.1, -.1, 0., .5]], [[-.2, .1, -.3, .1]]])
        np.testing.assert_array_equal(ex.fitness(replies, x, 'payoff'), [0, 2])
        np.testing.assert_array_equal(ex.fitness(-x[None], x, 'echo'), [0])

    def test_delay_and_linear_timing(self):
        # Inspect the clocks in the controls, using independent coefficients.
        taps = np.array([[.2, -.3, .5, -.1]])
        cue = np.array([1., 2., -1., .5])
        reply = cue @ ex.response('delay', taps)[0]
        expected = np.convolve(cue, taps[0])[3:7]
        np.testing.assert_allclose(reply, expected, atol=1e-14)
        w = np.random.default_rng(17).normal(0., .3, size=(4, 4))
        out = ex.response('linear', w.reshape(1, -1))[0]
        for i, j in itertools.product(range(4), repeat=2):
            self.assertAlmostEqual(out[i, j], np.linalg.matrix_power(w, 4+j-i)[0, 0])

    def test_worst_echo_over_box(self):
        m = np.random.default_rng(9).normal(size=(4, 4))
        errors = np.abs(ex.SIGNS @ m + ex.SIGNS)
        self.assertAlmostEqual(ex.metrics(m, ex.SIGNS)['worst_echo'], errors.max())

    def test_separate_selection_keeps_each_angles_own_retention(self):
        rng = np.random.default_rng(29)
        p = rng.uniform(*ex.layout('2')[:2], size=(ex.SIZE, 4))
        v = rng.normal(size=p.shape)
        winners, speeds = ex.select(p, v, ex.TRAIN, '2', 'echo', 'solo')
        for ids in [[0, 2], [1, 3]]:
            solo = p[:, ids]
            replies = ex.listen_rotors(solo, ex.TRAIN)
            order = np.argsort(-ex.fitness(replies, ex.TRAIN, 'echo'))
            np.testing.assert_array_equal(winners[:, ids], solo[order])
            np.testing.assert_array_equal(speeds[:, ids], v[order][:, ids])

    def test_repeatable_and_matched_start(self):
        first = ex.learn(13, '2', 'payoff', 'inertial')
        again = ex.learn(13, '2', 'payoff', 'inertial')
        plain = ex.learn(13, '2', 'payoff', 'plain')
        np.testing.assert_array_equal(first[1], plain[1])
        for g in first:
            np.testing.assert_array_equal(first[g], again[g])
        self.assertFalse(np.array_equal(first[ex.GENERATIONS], plain[ex.GENERATIONS]))


if __name__ == '__main__':
    unittest.main()
