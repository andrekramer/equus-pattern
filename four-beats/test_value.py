"""Check the timing, direction and private information of answer valuation."""
import unittest
from itertools import combinations

import numpy as np

import answer_value as value
import ask_value as ask
import disagreement as game
import fork_value as fork
import repeat_value as repeat
from test_curiosity import explicit_holes


class ValueTests(unittest.TestCase):
    def setUp(self):
        self.when = np.zeros((2, 1, 6))
        self.when[:, :, 0] = 1
        self.seed = 21

    def test_features_match_current_private_votes(self):
        listener, p, _, _, r, t = value.sample(self.seed, self.when)
        x = listener.read(p, r, t)
        for i in (0, len(t)//2, len(t)-1):
            tables = listener.tables[r[i], t[i]]
            for j in range(3):
                q = (int(p.usual[r[i], t[i]])+1+j) % 4
                col = tables[:, q]
                for k, size in ((1, 22), (2, 6)):
                    pairs = [a != b for a, b in combinations(col[:size], 2)]
                    self.assertAlmostEqual(x[i,j,k], np.mean(pairs))
                self.assertAlmostEqual(x[i,j,3], np.mean(col != col[0]))
                self.assertAlmostEqual(x[i,j,4], np.mean(tables[0] == q))

    def test_same_random_questions_with_zero_strength(self):
        expected = value.sample(self.seed, self.when)[1]
        modes = ('uniform', 'learned', 'shuffle')
        p = ask.practice(self.seed, self.when, np.zeros((2, len(modes), 6)), value.load(), modes)
        for j in range(len(modes)):
            np.testing.assert_array_equal(p.notes[j::len(modes)], expected.notes)
        np.testing.assert_array_equal(p.changes, p.fresh != p.usual)

    def test_replay_hides_next_answer_and_scores_later_predictions(self):
        _, p, music, correct, r, t = value.sample(self.seed, self.when)
        self.assertEqual((r[0], t[0], r[-1], t[-1]), (0, 0, 1, 94))
        side = np.array([0, 1])
        times = np.array([0, 94])
        branches = fork.branches(self.seed, self.when, p, music, correct, side, times)
        for i, step in enumerate(times):
            for j in range(3):
                pitch = (int(p.usual[i, step])+1+j) % 4
                force = np.full((2, game.T), -1)
                force[i, step] = pitch
                q = game.practice(self.seed, self.when, picker=value.Uniform(self.seed, 1),
                                  force=force)
                tape, right = game.perform(self.seed, q, game.SLIP, game.LENGTH)
                mask = np.zeros_like(q.hits)
                mask[i, step+1] = True
                table = explicit_holes(self.seed, q.notes, mask)[i]
                missed = table[tape[i, :-1]]
                original = q.tables[i, tape[i, :-1]]
                gain = right[i].sum()-(missed == tape[1-i, 1:]).sum()
                total = q.hits[i].sum()+right[i].sum()
                got = branches[i, j]
                np.testing.assert_array_equal(got[[0,1,3,4]], [gain, (missed != original).sum(),
                                                              total, q.notes[1-i, step+2]])
                if step == 0:
                    # Without the first answer to the new question, the refresh
                    # on the second beat can still vary the surviving tables.
                    pop = game.Tables(self.seed, 1)
                    pop.advance(q.notes[:, 0], q.notes[::-1, 1], None)
                    pop.counts[i, pitch, q.notes[1-i, 2]] -= 1
                    pop.advance(q.notes[:, 1], q.notes[::-1, 2], None)
                    hidden = game.disagreements(pop.tables)[i, pitch]
                    self.assertEqual(got[2], hidden-int(q.votes[i, 2, pitch]))

    def test_private_regression_and_feature_removal(self):
        rng = np.random.default_rng(21)
        x = rng.normal(size=(300, len(value.FEATURES)))
        x[:, 0] = 1.
        y = rng.normal(size=(300, 3))
        data = np.hstack((x, y))
        for cols in repeat.CUTS.values():
            w = repeat.fit(data.T @ data, cols)
            sub = x[:, cols[1:]]
            z = (sub-sub.mean(0))/sub.std(0)
            design = np.vstack([z, np.sqrt(value.RIDGE*len(z))*np.eye(z.shape[1])])
            target = np.vstack([y-y.mean(0), np.zeros((z.shape[1], 3))])
            beta = np.linalg.lstsq(design, target, rcond=None)[0]
            np.testing.assert_allclose(x @ w, y.mean(0)+z @ beta, atol=1e-8)


if __name__ == '__main__':
    unittest.main()
