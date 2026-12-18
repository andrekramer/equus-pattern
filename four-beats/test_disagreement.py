"""Independent scalar checks for disagreement, branch timing and answer value."""
import unittest
from itertools import combinations

import numpy as np

import curiosity
import disagreement as game
import evaluate_disagreement as test
import fork_disagreement as fork
import rank_disagreement as rank
import reciprocal
from test_curiosity import explicit_holes


def scalar(seed, w, intervention=None):
    """Use the original, unbatched players and explicitly enumerate voter pairs."""
    players = [reciprocal.Listener(seed, side, 'inertial', False) for side in (0, 1)]
    notes = [[p.opening for p in players]]
    hits, changes, votes = [], [], []
    for t in range(game.T):
        predictions, sung, changed, fractions = [], [], [], []
        for i, p in enumerate(players):
            own, heard = notes[-1][i], notes[-1][1-i]
            forecast, usual = p.decide(own, heard, t)
            fresh = p.tables[-1, heard]
            d = np.sum([a != b for a, b in combinations(p.tables[:-2], 2)], axis=0)
            fractions.append(d)
            inputs = [1, d[usual]/231, d[fresh]/231, bool(t and not hits[-1][i]),
                      usual == own, sum(c[i] for c in changes[-32:])/32]
            action = fresh if sum(a*b for a, b in zip(w[i], inputs)) > 0 else usual
            if intervention and (i, t) == intervention[:2]:
                action = intervention[2]
            predictions.append(forecast)
            sung.append(action)
            changed.append(action != usual)
        for i, p in enumerate(players):
            p.observe(notes[-1][i], sung[1-i])
        notes.append(sung)
        hits.append([x == y for x, y in zip(predictions, reversed(sung))])
        changes.append(changed)
        votes.append(fractions)
    return (np.array(notes).T, np.array(hits).T, np.array(changes).T,
            np.stack([p.leader()[0] for p in players]), np.array(votes).transpose(1, 0, 2))


class DisagreementTests(unittest.TestCase):
    def test_votes_ignore_random_immigrants_and_pitch_labels(self):
        x = np.zeros((1, 24, 4), int)
        x[0, :11, 1] = 1
        x[0, :1, 2] = 2
        x[0, :22, 3] = np.arange(22) % 4
        expected = np.array([[0, 121, 21, 181]])
        np.testing.assert_array_equal(game.disagreements(x), expected)
        x[:, -2:] = 3
        np.testing.assert_array_equal(game.disagreements(3-x), expected)
        np.testing.assert_array_equal(game.disagreements(x[:, :, ::-1]), expected[:, ::-1])

    def test_independent_private_populations(self):
        w = np.random.default_rng(42).normal(size=(2, 4, 6))
        p = game.practice(17, w)
        for i in range(4):
            expected = scalar(17, w[:, i])
            for v, want in zip((p.notes, p.hits, p.changes, p.tables, p.votes), expected):
                np.testing.assert_array_equal(v[i::4], want)
        _, hits = game.perform(17, p, .10, game.LENGTH)
        np.testing.assert_array_equal(game.points(17, w, 'own', game.LENGTH).ravel(),
                                      p.hits.sum(1)+hits.sum(1))

    def test_blind_original_and_scheduled_controls(self):
        w = np.random.default_rng(9).normal(size=(2, len(game.FITS), 6))
        blind = game.practice(11, w, 'blind')
        w[:, :, 1:3] = 0.
        old = curiosity.practice(11, w)
        for key in ('notes','changes','hits','tables'):
            np.testing.assert_array_equal(getattr(blind, key), getattr(old, key))
        ctrl = test.controls(11, w, blind.changes)
        requests = game.draws(11, 3, 1) < .125
        eighth = curiosity.practice(11, w[:, :1], override=requests.astype(int))
        np.testing.assert_array_equal(ctrl.notes.reshape(2, -1, game.T+1)[:, -1], eighth.notes)

    def test_exchange_and_relabelling(self):
        w = np.random.default_rng(21).normal(size=(2, 2, 6))
        rev = w.copy()
        rev[:, :, [1, 2]] = w[:, :, [2, 1]]
        p = game.practice(21, w, 'exchange')
        np.testing.assert_array_equal(p.notes, game.practice(21, rev).notes)
        w[:] = 0
        w[:, :, 1:3] = (-1, 1)
        p = game.practice(21, w, 'scrambled')
        perms = game.permutations(21, 2)
        mapped = np.take_along_axis(p.votes, perms, axis=2)
        usual = np.take_along_axis(mapped, p.usual[:, :, None], axis=2)
        fresh = np.take_along_axis(mapped, p.fresh[:, :, None], axis=2)
        np.testing.assert_array_equal(p.changes, (fresh > usual)[:, :, 0])
        np.testing.assert_array_equal(np.sort(mapped, axis=2), np.sort(p.votes, axis=2))

    def test_actual_and_counterfactual_answers_on_both_sides(self):
        w = np.zeros((2, 1, 6))
        w[:, :, 0] = 1
        seed = 99
        p = game.practice(seed, w)
        tape, hits = game.perform(seed, p, .1, game.LENGTH)
        times = np.array([np.flatnonzero(p.changes[0, :-1])[0],
                          np.flatnonzero(p.changes[1, :-1])[-1]])
        out = fork.branch(seed, w, p, tape, hits, np.array([0, 1]), times)
        for i, t in enumerate(times):
            for name, suffix in [('chosen',''), ('alt1','1'), ('alt2','2'), ('usual',None)]:
                pitch = int(out[name][i])
                notes, correct, _, tables, _ = scalar(seed, w[:, 0], (i, t, pitch))
                self.assertEqual(notes[i, t+1], pitch)
                self.assertEqual(notes[1-i, t+2], out['stay_answer' if suffix is None
                                                        else 'answer'+suffix][i])
                p.notes, p.tables = notes, tables
                transcript, right = game.perform(seed, p, .1, game.LENGTH)
                key = 'stay' if suffix is None else 'score'+suffix
                self.assertEqual(correct[i].sum()+right[i].sum(), out[key][i])
                if suffix is not None:
                    mask = np.zeros_like(p.hits)
                    mask[i, t+1] = True
                    changed = explicit_holes(seed, notes, mask)
                    score = (changed[i, transcript[i, :-1]] == transcript[1-i, 1:]).sum()
                    self.assertEqual(out['lost'+suffix][i], right[i].sum()-score)

    def test_ranker_cannot_change_whether_to_depart_on_same_state(self):
        when = np.zeros((2, 1, 6))
        when[:, :, 0] = 1.
        w = np.zeros((2, 4, 6))
        w[:, :, 0] = 1.
        p = rank.rank(8, when, w, rank.MODES)
        np.testing.assert_array_equal(p.changes, p.fresh != p.usual)
        np.testing.assert_array_equal(p.notes[3::4], game.practice(8, when, 'blind').notes)
        selected = np.take_along_axis(p.votes, p.notes[:, 1:, None], axis=2)[:, :, 0]
        candidates = p.votes[p.usual[:, :, None] != np.arange(4)].reshape(8, game.T, 3)
        for i, func in ((0, np.max), (2, np.min)):
            ix = p.changes[i::4]
            np.testing.assert_array_equal(selected[i::4][ix], func(candidates[i::4], axis=2)[ix])


if __name__ == '__main__':
    unittest.main()
