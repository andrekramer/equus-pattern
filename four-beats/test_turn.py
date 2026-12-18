"""Physics, information boundary and paired comparisons for a turning pair."""
import unittest

import numpy as np

import bell_pair as bell
import fork_turn
import turn


class TurnTests(unittest.TestCase):
    def test_rotating_the_state_directly(self):
        # Explicitly rotate the ket. The simulation instead rotates the two bras.
        angles = np.random.default_rng(0).uniform(-np.pi, np.pi, (11, 4))
        psi = np.array([1., 0., 0., 1.]) / np.sqrt(2)
        for phi in (-1.2, 0., .37, np.pi):
            c, s = np.cos(phi/2), np.sin(phi/2)
            state = np.kron(np.eye(2), [[c, -s], [s, c]]) @ psi
            expected = np.zeros((len(angles), 4))
            for i, x, y in np.ndindex(len(angles), 2, 2):
                basis = bell.basis(angles[i])
                bits = (np.kron(basis[x], basis[2+y]) @ state).reshape(2, 2)**2
                for axis in (0, 1):
                    np.testing.assert_allclose(bits.sum(axis), .5, atol=2e-15, rtol=0)
                expected[i, 2*x+y] = np.trace(bits[:, ::-1] if x*y else bits)
            np.testing.assert_allclose(turn.cells(angles, phi), expected, atol=2e-15, rtol=0)
            stats = turn.diagnostics(angles, np.full(len(angles), phi))
            np.testing.assert_allclose(stats['win'], expected.mean(axis=1), atol=2e-15, rtol=0)
            self.assertTrue((stats['win'] <= stats['fit'] + 1e-15).all())

    def test_path_and_optimal_teams(self):
        base = np.deg2rad([0., 90., 45., -45.])
        ceiling = .5 + np.sqrt(2)/4
        for seed in (0, 1):
            phi = turn.path(seed, 2)
            self.assertEqual(phi[-1], 0.)
            self.assertAlmostEqual(phi[turn.LEG-1], (-1)**seed * np.pi)
            np.testing.assert_allclose(np.abs(np.diff(phi, prepend=0)), np.deg2rad(2))
            # Either player can do all the compensating. There is no unique axis.
            for part in (0, .5, 1):
                angles = base + phi[:, None] * np.array([-part, -part, 1-part, 1-part])
                stats = turn.diagnostics(angles, phi)
                np.testing.assert_allclose(stats['win'], ceiling, atol=2e-15, rtol=0)
                np.testing.assert_allclose(stats['error'], 0., atol=1e-12)
                frozen = .5 + np.sqrt(2)/4 * np.cos(phi-phi[0])
                np.testing.assert_allclose(stats['frozen'], frozen, atol=2e-15, rtol=0)
            angles = np.tile(base, (len(phi), 1))
            angles[:, 2:] += np.roll(phi, 1)[:, None]
            np.testing.assert_allclose(turn.diagnostics(angles, phi)['lag'], 2., atol=1e-12)

    def test_incumbent_has_no_lookahead(self):
        turn_at = 25
        source = turn.path(0, 1)
        changed = source.copy()
        changed[turn_at:] *= -1
        for method in ('inertial', 'plain', 'sign'):
            for shots in (0, 32):
                a = turn.train(0, shots, 'middle', method, source)
                b = turn.train(0, shots, 'middle', method, changed)
                np.testing.assert_array_equal(a[:turn_at+1], b[:turn_at+1])
                self.assertFalse(np.array_equal(a[turn_at+1:], b[turn_at+1:]))
                np.testing.assert_array_equal(a, turn.train(0, shots, 'middle', method, source))

    def test_flip_only_affects_future_leaders(self):
        a, settings, score = fork_turn.fork(1, 4096, False, False)
        b, other, changed = fork_turn.fork(1, 4096, False, True)
        np.testing.assert_array_equal(a, b)
        first = turn.LEG + 1
        np.testing.assert_array_equal(settings[:first], other[:first])
        np.testing.assert_array_equal(score[:first], changed[:first])
        self.assertEqual(len(changed[first:]), fork_turn.HORIZON)
        self.assertFalse(np.array_equal(score[first:], changed[first:]))

    def test_proposal_control_preserves_parents(self):
        rng = np.random.default_rng(5)
        angles = rng.uniform(-np.pi, np.pi, (turn.ex.SIZE, 4))
        velocity = rng.standard_normal(angles.shape)
        children = []
        for method in ('inertial', 'plain', 'sign'):
            a, v = angles.copy(), velocity.copy()
            turn.propose(np.random.default_rng(6), np.random.default_rng(0), a, v, .1, method)
            keep = turn.ex.KEEP
            np.testing.assert_array_equal(a[:keep], angles[:keep])
            np.testing.assert_array_equal(v[:keep], velocity[:keep])
            if method == 'sign':
                # Verify each inherited sign independently of the wrapped angles.
                sign = np.random.default_rng(0).choice([-1, 1], size=(keep, 1))
                self.assertEqual(set(sign.ravel()), {-1, 1})
                noise = np.random.default_rng(6).normal(size=v[keep:].shape)
                parent = np.arange(len(noise)-2) % keep
                beta = turn.ex.BETA
                expected = beta * sign[parent] * velocity[parent] + np.sqrt(1-beta**2)*noise[:-2]
                np.testing.assert_allclose(v[keep:-2], expected)
            children.append(a)
        for a in children[1:]:
            np.testing.assert_array_equal(a[-2:], children[0][-2:])
            self.assertFalse(np.array_equal(a, children[0]))


if __name__ == '__main__':
    unittest.main()
