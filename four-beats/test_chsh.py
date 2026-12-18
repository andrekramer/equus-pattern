"""CHSH information boundary, scoring, and search checks."""
from itertools import product
import unittest

import numpy as np

import audit_chsh as audit
import chsh as game


class CHSHTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = np.array(list(product(range(2), repeat=12)), dtype=np.int8)

    def test_full_game_against_independent_scalar_replay(self):
        codes = [game.bits(p) for p in self.plans]
        for field in (*game.FIELDS, 'flipped'):
            a, b = game.decisions(self.plans, game.PANEL, field)
            x, y = game.PANEL[:, :2].T
            cells = ((a ^ b) == (x & y)).reshape(len(codes), 4, 8).sum(axis=-1)
            np.testing.assert_array_equal(cells, [audit.counts(p, field) for p in codes])
            np.testing.assert_array_equal(cells.sum(axis=1), game.wins(self.plans, game.PANEL, field))
            if field in ('private', 'prepared', 'decoy'):
                # Condition on every choice of coins, leaving just the four questions.
                fixed = ((a ^ b) == (x & y)).reshape(len(codes), 4, 8).sum(axis=1)
                self.assertTrue(np.isin(fixed, (1, 3)).all())

    def test_only_live_message_can_convey_current_question(self):
        for field in game.FIELDS:
            a, b = game.decisions(self.plans, game.PANEL, field)
            for col in range(5):
                changed = game.PANEL.copy()
                changed[:, col] ^= 1
                a2, b2 = game.decisions(self.plans, changed, field)
                if col not in (0, 2):
                    np.testing.assert_array_equal(a, a2)
                if col == 0:
                    self.assertEqual(bool(np.any(b != b2)), field == 'live')
            # If the writer is constant, Bob loses access to x even in the live arm.
            muted = self.plans.copy()
            muted[:, 4:8] = 0
            self.assertLessEqual(game.wins(muted, game.PANEL, field).max(), 24)

    def test_capacity_and_frozen_messages(self):
        # Both always nod. The winning exception is absent.
        self.assertEqual(audit.counts('000000000000', 'prepared'), (8, 8, 8, 0))
        top = self.plans[game.wins(self.plans, game.PANEL, 'live') == 32]
        self.assertEqual(len(top), 8)
        self.assertEqual({game.bits(p[4:8]) for p in top}, {'0011', '1100'})
        for field, expected in [('decoy', 24), ('prepared', 24), ('flipped', 16)]:
            np.testing.assert_equal(game.wins(top, game.PANEL, field), np.full(8, expected))

    def test_matched_initialisation_and_repeatability(self):
        initial, leaders, _ = game.train(6, 'live', 'inertial')
        for field, method in product(game.FIELDS, game.METHODS):
            pool, other, _ = game.train(6, field, method)
            np.testing.assert_array_equal(initial, pool)
            if field == 'live':
                np.testing.assert_array_equal(leaders[0], other[0])
                if method == 'inertial':
                    np.testing.assert_array_equal(leaders, other)


if __name__ == '__main__':
    unittest.main()
