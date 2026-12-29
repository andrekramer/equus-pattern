"""Check one-bill credit, feedback isolation and independent transfer."""
import unittest

import numpy as np

import audit_decision_credit as audit
import audit_readiness as ar
import decision_credit as dc
import memory_span as ms


class CreditTests(unittest.TestCase):
    def test_credit_expectation_and_agreement(self):
        q = np.array([0., .1, .5, .9, 1.])
        for p in (.1, .35, .5, .9):
            for baseline in (0, 51, 122):
                a = dc.credit(q, p, True, 30, baseline)
                b = dc.credit(q, p, False, 110, baseline)
                np.testing.assert_allclose(p*a + (1-p)*b, (q-p)*(30-110), atol=1e-12)
        for p in (0., 1.):
            np.testing.assert_array_equal(dc.credit(np.full(4, p), p, bool(p), 75, 0), 0)

    def test_unseen_arm_and_one_bill(self):
        # All histories agree until the shortest has lost its only hold.
        judge = dc.Judge((1,), 'decision')
        for i in range(17):
            act = np.array([i != 0])
            for h in judge.agent.histories:
                h.observe(act, np.array([10 if i else 40]))
        judge.n = 17
        judge.recent[-1] = -1
        vote = judge.vote(np.array([.05]))
        np.testing.assert_allclose(vote.advice[:, 0], [.9, .9, .9, 0])
        self.assertEqual(vote.probability[0], .1)
        self.assertTrue(vote.allow[0])
        delta, _ = judge.observe(vote, np.array([35]))
        np.testing.assert_allclose(delta[:, 0], (vote.advice[:, 0]-.1)*(35-200/17)/.1)

    def test_hidden_data_and_simultaneous_forecasts(self):
        data = ar.load(dc.ARCHIVE, ranges=dc.RANGES)['main']
        world = ms.draws('main', 1, ranges=dc.RANGES)
        future = world.lasting('LHL')
        for mode in ('practice', 'decision', 'forecast'):
            run = dc.play(data, world.order, future, world.action, mode)
            # Every history is visited once. Replace everything but the single
            # practice bill selected at each visit, including all test panels.
            masked = np.full_like(data, 8888)
            rows = (world.order, np.arange(4), run.actions[:, 0].astype(int), future, 0)
            masked[rows] = data[rows]
            rerun = dc.play(masked, world.order, future, world.action, mode)
            for attr in ('actions', 'disagreement', 'decision', 'forecast'):
                np.testing.assert_array_equal(getattr(run, attr), getattr(rerun, attr))
            self.assertFalse(np.array_equal(run.paid, rerun.paid))
            self.assertFalse(run.disagreement[:48].any())

    def test_plan_and_disjoint_samples(self):
        seen = set()
        for schedules in (ms.RANGES, dc.RANGES):
            for sample in schedules.values():
                self.assertTrue(seen.isdisjoint(sample))
                seen.update(sample)
        cases, order, _, _ = dc.practice_draws('repeat', 0, 5)
        self.assertTrue((np.sort(cases, axis=0) == np.arange(6)[:, None]).all())
        self.assertTrue((np.sort(order, axis=0) == np.arange(672)[:, None]).all())

    def test_transfer_keeps_fits_and_ignores_observer_scores(self):
        rng = np.random.default_rng(583)
        records = rng.random((6, 4, 4, 3, 4))
        picked = audit.picks(records)
        records[:, 2:] = np.nan
        np.testing.assert_array_equal(picked, audit.picks(records))
        fixed = rng.random((6, 4, 7, 4))
        costs = audit.transfer(fixed, picked)
        for (rule, learner, fit), length in np.ndenumerate(picked):
            np.testing.assert_allclose(costs[rule, learner, fit], fixed[:, length, :, fit].mean(0))

    def test_no_current_action_in_previous_window(self):
        x = np.random.default_rng(87).random((672, 2, 4)) < .2
        reference = np.stack([x[t-48:t].sum(0) for t in range(96, len(x))])
        np.testing.assert_array_equal(dc.window_counts(x), np.bincount(reference.ravel(), minlength=49))


if __name__ == '__main__':
    unittest.main()
