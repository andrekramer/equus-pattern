"""Checks of the Bell simulator, optimizer and independent angle audit."""
import unittest

import numpy as np

import audit_bell_pair as audit
import bell_pair as game


class BellPairTests(unittest.TestCase):
    def setUp(self):
        self.angles = np.random.default_rng(6).uniform(-np.pi, np.pi, (19, 4))

    def test_born_rule_against_two_qubit_projectors(self):
        # Direct density-matrix check in basis 00, 01, 10, 11.
        X, Z = np.array([[0., 1.], [1., 0.]]), np.diag([1., -1.])
        psi = np.array([1., 0., 0., 1.]) / np.sqrt(2.)
        density = np.outer(psi, psi)

        def project(theta, result):
            obs = np.cos(theta)*Z + np.sin(theta)*X
            return (np.eye(2) + (-1)**result * obs) / 2

        for state, rho in [('bell', density), ('dephased', np.diag(density.diagonal()))]:
            p = game.joint(self.angles, state)
            expected = np.empty_like(p)
            for i, x, y, a, b in np.ndindex(p.shape):
                angles = self.angles[i]
                proj = np.kron(project(angles[x], a), project(angles[2+y], b))
                expected[i, x, y, a, b] = np.trace(rho @ proj)
            np.testing.assert_allclose(p, expected, atol=2e-15, rtol=0)

    def test_normalisation_and_local_marginals(self):
        for state in ('bell', 'dephased'):
            p = game.joint(self.angles, state)
            self.assertGreaterEqual(p.min(), 0)
            np.testing.assert_allclose(p.sum(axis=(-2, -1)), 1., atol=1e-15, rtol=0)
            # Each player's bit stays fair at every setting of the other player.
            for axis in (-1, -2):
                np.testing.assert_allclose(p.sum(axis=axis), .5, atol=1e-15, rtol=0)
            independent = [audit.probability(row, state) for row in self.angles]
            rate = game.win_cells(self.angles, state).mean(axis=1)
            np.testing.assert_allclose(rate, independent, atol=2e-15, rtol=0)

    def test_reference_cases_are_only_used_for_testing(self):
        settings = np.deg2rad([[0., 90., 45., -45.]])
        for equivalent in (settings, settings + 2.75, -settings - .7):
            np.testing.assert_allclose(game.win_cells(equivalent, 'bell'), audit.LIMIT)
            np.testing.assert_allclose(audit.relative(equivalent), [[0, 90, 45, -45]])
        for state in ('bell', 'dephased'):
            np.testing.assert_allclose(game.win_cells(np.zeros((1, 4)), state),
                                       [[1., 1., 1., 0.]])
        self.assertLessEqual(game.win_cells(self.angles, 'dephased').mean(axis=1).max(), .75)

    def test_dephasing_frozen_optimal_settings(self):
        axes = np.deg2rad([0., 90., 45., -45.])
        turns = np.linspace(-np.pi, np.pi, 21)[:, None]
        for team in (turns + axes, turns - axes):
            actual = game.win_cells(team, 'dephased').mean(axis=1)
            np.testing.assert_allclose(actual, .5 + np.sqrt(2)/8, atol=1e-15, rtol=0)

    def test_same_initial_draw_and_feedback_budget(self):
        for shots in (32, 0):
            first = game.train(17, 'bell', shots, 'inertial')
            again = game.train(17, 'bell', shots, 'inertial')
            np.testing.assert_array_equal(first[0], again[0])
            self.assertEqual(first[1], again[1])
            for method in ('plain', 'random'):
                other, _ = game.train(17, 'bell', shots, method)
                np.testing.assert_array_equal(first[0][0], other[0])
            if shots:
                self.assertTrue((first[1]*shots).is_integer())
            else:
                self.assertAlmostEqual(first[1], audit.probability(first[0][-1], 'bell'))

    def test_frozen_leaders_obey_their_bounds(self):
        groups = audit.load()
        for (state, _, _), rows in groups.items():
            limit = audit.LIMIT if state == 'bell' else .75
            for row in rows:
                settings = [float(row[k]) for k in game.LABELS]
                rate = audit.probability(settings, state)
                self.assertLessEqual(rate, limit + 2e-15)
                self.assertAlmostEqual(rate, float(row['win96']), places=14)


if __name__ == '__main__':
    unittest.main()
