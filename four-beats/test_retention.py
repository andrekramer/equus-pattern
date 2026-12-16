"""Behavioural and budget checks for the learned rule."""
import unittest

import numpy as np

import experiment as ex
import retention as r
import switch as sw


class RetentionTests(unittest.TestCase):
    def test_zero_rule_reproduces_the_old_population(self):
        seed = 71
        old = sw.Population(seed, '4', 'mixed', 'inertial')
        data = np.random.default_rng([seed, 1])
        for pop, _, recall in r.walk(seed, np.zeros(r.DIM), 'A'*48 + 'B'*47 + 'A'*31):
            x = ex.phrases(data, ex.TRAIN, ex.BATCH)
            old.play(x, sw.partner(x, 'A' if old.age < 48 or old.age >= 95 else 'B'))
            self.assertFalse(recall.any() or pop.idle.any())
            np.testing.assert_array_equal(pop.p[0, :r.PARENTS], old.p[:r.PARENTS])
            np.testing.assert_array_equal(pop.v[0, :r.PARENTS], old.v[:r.PARENTS])

    def test_idle_teams_use_places_and_receive_no_scores(self):
        rules = np.zeros((2, r.DIM))
        rules[1, 0] = 1.     # always keep every available loser in the second row
        pop = r.Teams(2, rules)
        calls = []
        def reward(y):
            calls.append(len(y))
            return np.zeros(len(y))
        for _ in range(12):
            pop.play(ex.TRAIN, reward)
            self.assertEqual(pop.p.shape, (2, r.TEAMS, r.PARAMS))
            np.testing.assert_equal(pop.idle.sum(axis=1), [0, r.CHILDREN])
            self.assertFalse(pop.idle[:, :r.PARENTS].any())
            self.assertFalse(pop.idle[:, -2:].any())
        self.assertEqual(calls, [2*r.TEAMS] + [2*r.TEAMS-r.CHILDREN]*11)

    def test_unscored_team_only_earns_credit_on_next_batch(self):
        rule = np.zeros(r.DIM)
        rule[[0, 4]] = 1.
        pop = r.Teams(17, rule)
        def reward(y):
            scores = np.zeros(len(y))
            scores[0] = -r.SCALE/2
            return scores
        pay, got = pop.play(ex.TRAIN, reward)
        self.assertFalse(got[0])
        self.assertEqual(pay[0], -.5)
        idle = pop.p[0, pop.idle[0]].copy()
        pay, got = pop.play(ex.TRAIN, reward)
        self.assertTrue(got[0])
        self.assertTrue(np.any(np.all(idle == pop.p[0, 0], axis=1)))
        self.assertEqual(pay[0], -.5)
        self.assertEqual(pop.last[0, 0], 0.)
        self.assertFalse(pop.idle[0, 0])

    def test_newborns_do_not_inherit_success(self):
        pop = r.Teams(4, np.zeros(r.DIM))
        pop.play(ex.TRAIN, lambda y: np.ones(len(y))*r.SCALE)
        pop.play(ex.TRAIN, lambda y: np.zeros(len(y)))
        self.assertTrue(np.all(pop.peak[0, :r.PARENTS] == 1.))
        self.assertTrue(np.all(pop.peak[0, r.PARENTS:] == 0.))

    def test_batched_evolution_has_no_cross_population_information(self):
        rules = r.sample_rules(np.random.default_rng(99), 4)
        seq = r.practice(24)[:45]
        together = r.walk(18, rules, seq)
        separate = [r.walk(18, rule, seq) for rule in rules]
        for joined, *alone in zip(together, *separate):
            for i, (pop, pay, got) in enumerate(alone):
                np.testing.assert_equal(pop.p[0, :r.PARENTS], joined[0].p[i, :r.PARENTS])
                np.testing.assert_equal(pop.idle[0], joined[0].idle[i])
                self.assertEqual((pay[0], got[0]), (joined[1][i], joined[2][i]))

    def test_future_order_is_hidden(self):
        rules = r.sample_rules(np.random.default_rng(99), 5)
        change = r.walk(6, rules, 'A'*40 + 'B')
        same = r.walk(6, rules, 'A'*41)
        for _ in range(40):
            a, b = next(change), next(same)
            np.testing.assert_equal(a[0].p, b[0].p)
            np.testing.assert_equal(a[0].idle, b[0].idle)
            np.testing.assert_equal(a[2], b[2])


if __name__ == '__main__':
    unittest.main()
