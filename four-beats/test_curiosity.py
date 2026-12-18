"""Independent scalar checks of practice, performance and delayed evidence."""
import unittest

import numpy as np

import curiosity as game
import evaluate_curiosity as check
import experiment as ex
import reciprocal as original
import target_curiosity as target


def scalar(seed, weights):
    players = [original.Listener(seed, i, 'inertial', False) for i in range(2)]
    current = [p.opening for p in players]
    notes, hits, changes = [current], [], []
    for t in range(game.T):
        predicted, sung, changed = [], [], []
        for i, p in enumerate(players):
            x, y = current[i], current[1-i]
            guess, default = p.decide(x, y, t)
            other = p.tables[-1, y]
            past = [k for k, _ in p.history]
            features = [1, past.count(default)/32, past.count(other)/32,
                        bool(t and not hits[-1][i]), x == default,
                        sum(c[i] for c in changes[-32:])/32]
            value = sum(w*f for w, f in zip(weights[i], features))
            action = other if value > 0 else default
            predicted.append(guess)
            sung.append(action)
            changed.append(action != default)
        for i, p in enumerate(players):
            p.observe(current[i], sung[1-i])
        hits.append([p == y for p, y in zip(predicted, reversed(sung))])
        changes.append(changed)
        notes.append(sung)
        current = sung
    return (np.array(notes).T, np.array(hits).T, np.array(changes).T,
            np.array([p.leader()[0] for p in players]))


def explicit_holes(seed, notes, dropped):
    """Score from scratch over real time slots instead of modifying counts."""
    tables = []
    for i in (0, 1):
        p = original.Listener(seed, i, 'inertial', False)
        for t in range(game.T):
            scores = np.zeros(ex.SIZE, int)
            for j in range(max(0, t-31), t+1):
                if not dropped[i, j]:
                    scores += p.tables[:, notes[i, j]] == notes[1-i, j+1]
            rank = np.argsort(-scores, kind='stable')
            p.p, p.v = p.p[rank], p.v[rank]
            ex.vary(p.rng, '4', original.BOUNDS[4], p.p, p.v, 1., 'inertial')
            p.tables = original.decode(p.p)
        tables.append(p.leader()[0])
    return np.stack(tables)


class CuriosityTests(unittest.TestCase):
    def test_same_as_independent_listeners(self):
        weights = np.random.default_rng(7).normal(size=(2, 5, game.DIM))
        p = game.practice(1, weights)
        for i in range(5):
            expected = scalar(1, weights[:, i])
            for v, want in zip((p.notes, p.hits, p.changes, p.tables), expected):
                np.testing.assert_array_equal(v[i::5], want)

    def test_performance_and_private_points(self):
        w = np.random.default_rng(8).normal(size=(2, 3, game.DIM))
        p = game.practice(2, w)
        for cond, risk in [('reliable', 0), ('slipping', .10)]:
            played, correct = game.perform(2, p, risk, 384)
            np.testing.assert_array_equal(played[:, 0], p.notes[:, -1])
            for i in range(6):
                j = (i+3) % 6
                slip = np.random.default_rng([2, i//3, 20]).random(384) < risk
                expected = (p.tables[i, played[j, :-1]] + slip) % 4
                np.testing.assert_array_equal(played[i, 1:], expected)
                np.testing.assert_array_equal(correct[i], p.tables[i, played[i, :-1]] == played[j, 1:])
            direct = p.hits.sum(1)+correct.sum(1)
            np.testing.assert_array_equal(direct, game.points(2, w, cond, 384).ravel())
            shorter, _ = game.perform(2, p, risk, 96)
            np.testing.assert_array_equal(played[:, :97], shorter)

    def test_only_current_and_earlier_information(self):
        w = np.zeros((2, 2, game.DIM))
        forced = np.zeros((4, game.T), int)
        forced[1, 25] = 2
        p = game.practice(3, w, override=forced)
        np.testing.assert_array_equal(p.notes[0, :26], p.notes[1, :26])
        np.testing.assert_array_equal(p.notes[2, :27], p.notes[3, :27])
        self.assertNotEqual(p.notes[0, 26], p.notes[1, 26])
        self.assertEqual(p.hits[0, 25], p.hits[1, 25])

    def test_hiding_an_answer_not_a_prompt(self):
        w = np.zeros((2, 1, game.DIM))
        w[:, :, 0] = 1
        p = game.practice(4, w)
        drop, sham = check.hide_masks(4, p)
        self.assertFalse(drop[:, 0].any())
        np.testing.assert_array_equal(drop[:, 1:], (p.changes & p.offered)[:, :-1])
        self.assertTrue(drop.any())
        np.testing.assert_array_equal(drop.reshape(2, -1, 16).sum(2),
                                      sham.reshape(2, -1, 16).sum(2))
        np.testing.assert_array_equal(check.reconstruct(4, p.notes, np.zeros_like(drop)), p.tables)
        for mask in (drop, sham):
            np.testing.assert_array_equal(check.reconstruct(4, p.notes, mask),
                                          explicit_holes(4, p.notes, mask))
        transcript, _ = game.perform(4, p, .1, 384)
        _, gone, random = check.transcript_test(4, p, transcript)
        for mask, scores in ((drop, gone), (sham, random)):
            alt = explicit_holes(4, p.notes, mask)
            right = np.take_along_axis(alt, transcript[:, :-1], axis=1) == transcript[::-1, 1:]
            np.testing.assert_array_equal(scores, right.sum(1))

    def test_actual_offers_and_counts_in_forced_controls(self):
        w = np.zeros((2, 1, game.DIM))
        for mode in (2, 3):
            p = game.practice(5, w, override=np.full((2, game.T), mode))
            self.assertTrue(p.changes.all())
            attempts, sought = target.opportunities(p)
            for i in (0, 1):
                count = picked = 0
                for t in range(game.T):
                    prior = set(p.notes[i, max(0, t-32):t])
                    resulting_note = p.notes[i, t+1]
                    if p.offered[i, t]:
                        self.assertNotIn(resulting_note, prior)
                    if len(prior) == 3 and not p.reverse_offer[i, t]:
                        count += 1
                        picked += int(resulting_note not in prior)
                self.assertEqual((count, picked), (attempts[i], sought[i]))

    def test_mask_keeps_budgets(self):
        changes = np.random.default_rng(8).random((6, game.T)) < .14
        mask = check.matched(0, changes)
        np.testing.assert_array_equal(mask.sum(axis=1), changes.sum(axis=1))
        self.assertFalse(np.array_equal(changes, mask))


if __name__ == '__main__':
    unittest.main()
