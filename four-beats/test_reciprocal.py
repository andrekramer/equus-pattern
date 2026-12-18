"""Information available to the two listeners and exact frozen evaluations."""
import unittest

import numpy as np

import audit_reciprocal as audit
import reciprocal as game


class ReciprocalTests(unittest.TestCase):
    def test_roles_and_reveal(self):
        a = game.Listener(4, 0, 'inertial', False)
        b = game.Listener(4, 1, 'inertial', False)
        self.assertFalse(np.shares_memory(a.p, b.p))
        a.tables[0] = [2, 0, 3, 1]
        b.tables[0] = [1, 0, 2, 3]
        self.assertEqual(a.decide(0, 2, 0), (2, 3))
        self.assertEqual(b.decide(2, 0, 0), (2, 1))
        prior = b.p.copy()
        a.observe(0, 1)
        np.testing.assert_array_equal(b.p, prior)
        self.assertEqual(b.decide(2, 0, 0), (2, 1))
        self.assertEqual(a.counts[0, 1], 1)
        self.assertEqual(b.counts.sum(), 0)

    def test_counter_equals_explicit_last_32(self):
        for method in ('inertial', 'plain', 'random', 'separate'):
            player = game.Listener(6, 0, method, False)
            past = []
            for pair in np.random.default_rng(91).integers(4, size=(72, 2)):
                past.append(tuple(pair))
                candidates = player.tables.copy()
                scores = [sum(row[x] == y for x, y in past[-32:]) for row in candidates]
                player.observe(*pair)
                np.testing.assert_array_equal(player.tables[0], candidates[np.argmax(scores)])
                self.assertEqual(player.counts.sum(), min(len(past), 32))

    def test_exploration_changes_only_played_note(self):
        p = game.Listener(4, 1, 'inertial', True)
        p.tables[0] = [3, 2, 1, 0]
        p.tables[-1] = [0, 1, 2, 3]
        p.probes[:2] = [False, True]
        self.assertEqual(p.decide(1, 3, 0), (2, 0))
        self.assertEqual(p.decide(1, 3, 1), (2, 3))

    def test_manual_simultaneous_replay(self):
        for arm in game.ARMS:
            players = [game.Listener(9, side, arm[1], arm[0]) for side in (0, 1)]
            notes, guesses, left, right = game.train(9, *arm)
            for t, (a, b) in enumerate(notes[:-1]):
                guess_b, play_a = players[0].decide(a, b, t)
                guess_a, play_b = players[1].decide(b, a, t)
                self.assertEqual(tuple(guesses[t]), (guess_a, guess_b))
                self.assertEqual(tuple(notes[t+1]), (play_a, play_b))
                # Reverse the order of private updates.
                players[1].observe(b, play_a)
                players[0].observe(a, play_b)
            np.testing.assert_array_equal(players[0].leader(), left)
            np.testing.assert_array_equal(players[1].leader(), right)

    def test_perfect_forecast_can_hide_a_disagreement(self):
        a, b = (1, 3, 1, 2), (2, 3, 1, 2)
        plans = a, a, b, b
        before, cycle, correct = audit.continuation(plans, (2, 1))
        self.assertEqual((len(before), len(cycle), all(correct)), (0, 6, True))
        self.assertEqual(audit.play(plans, (0, 1)), ((3, 2), (3, 1)))
        self.assertEqual(sum(x == y for x, y in
                             (audit.play(plans, s) for s in audit.STATES)), 9)

    def test_transient_counts_and_echo_does_not_pass(self):
        echo = tuple(range(4))
        r = dict(played='1'*193, predicted='4'*192, method='fixed', explore='1',
                 alice_play='0123', alice_predict='0123', bob_play='0123', bob_predict='0123')
        m = audit.measure(r)
        self.assertTrue(m['full'])
        self.assertFalse(m['success'])
        self.assertEqual(m['period'], 2)
        zeros = (0,)*4
        pre, cycle, correct = audit.continuation((echo, zeros, zeros, zeros), (1, 0))
        self.assertEqual((pre, cycle, correct), ([(1, 0)], [(0, 0)], [False, True]))

    def test_swap_against_all_crossed_tables(self):
        sample = [game.record(seed, False, 'inertial') for seed in range(4)]
        outcomes = []
        for i, row in enumerate(sample):
            for j, other in enumerate(sample):
                if i == j:
                    continue
                tables = audit.rules(row)[:2] + audit.rules(other)[2:]
                outcomes.extend(x == y for x, y in (audit.play(tables, s) for s in audit.STATES))
        self.assertAlmostEqual(audit.swapped(sample), np.mean(outcomes))


if __name__ == '__main__':
    unittest.main()
