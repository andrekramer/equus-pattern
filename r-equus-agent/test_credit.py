"""Independent single-hand checks of the lifetime decision-credit replay."""

import unittest

import numpy as np

import evaluate_credit as credit
from discount_exact import bill
from learn_norm import miss_chance, start_at
from one_hand import probability
from price_four_way import Memory, move
from train_norm import STARTS, TARGETS, TICKS


def observe(name, gate, start, cues, chosen, report):
    """Run one selected hand. The caller only bills its actual issued answer."""
    active = {c: Memory(start_at(STARTS[start]).value) for c in range(3)}
    rules = [(*gate[:6], c, c) for c in range(3)]
    total = tail = count = joint = solo = 0
    mask = 7
    for t, cue in enumerate(cues):
        options = {c: move(name, rules[c], s, "RB"[cue]) for c, s in active.items()}
        hand, act = options[chosen]
        agreeing = {c: s for c, (s, decision) in options.items() if decision == act}
        assert all(s.angle == hand.angle for s in agreeing.values())
        miss = report(t, probability(hand.angle))
        active = {c: bill(rules[c], s, act, miss) for c, s in agreeing.items()}
        total += miss
        if len(active) < 3:
            count += 1
            tail += miss
            if len(active) == 2:
                mask = sum(1 << c for c in active)
                joint += TICKS*miss-1
            else:
                solo += TICKS*miss-1
    return total, tail, count, mask, joint, solo


class DecisionCredit(unittest.TestCase):
    def test_using_only_the_actual_hand_and_its_reports(self):
        rng = np.random.default_rng(915)
        data = credit.environments(rng, credit.regimes(2, "quiet-first", block=24))
        start, jobs, cues, coins = data
        gate = [3, 2, 4, 2, 2, 1, 0, 1, 16]
        fixed = [5, 1, 6, 2, 2, -1, 1]
        for fast, name in (("run", "balance"), ("momentum", "both")):
            trace = []
            b, _ = credit.outcomes(fast, gate, fixed, data, trace=trace)
            obs = credit.records(trace, start.shape)
            self.assertTrue((obs[..., credit.LENGTH] > 0).any())
            np.testing.assert_array_equal(obs[..., credit.TOTAL], b[..., :3])
            for i, j in np.ndindex(start.shape):
                def report(t, p):
                    q = TARGETS[jobs[i, j, t]]
                    return int(coins[i, j, t] < miss_chance(p, q))
                for cap in range(3):
                    one = observe(name, gate, start[i, j], cues[i, j], cap, report)
                    np.testing.assert_array_equal(one, obs[i, j, cap])

    def test_two_splits_reunion_and_last_tick(self):
        trace = []
        for t in range(TICKS):
            answers = [.5, .5, .5]
            reports = [0, 0, 0]
            if t == 0:
                reports = [1, 1, 1]  # shared beginning
            if t == 2:
                answers, reports = [.6, .5, .5], [0, 1, 1]
            if t == 4:
                reports = [1, 1, 1]  # agreement now cannot restore cap 0
            if t == TICKS-1:
                answers, reports = [.5, .5, .6], [0, 0, 1]
            trace.append((np.array(answers)[None, :, None], None, None,
                          np.array(reports)[None, :, None]))
        obs = credit.records(trace, (1,))[0]
        np.testing.assert_array_equal(obs, [[2, 1, 10, 7, 0, 2],
                                            [3, 2, 10, 6, 15, -1],
                                            [4, 3, 10, 6, 15, 11]])
        self.check_unbiased(obs)
        zero = np.zeros((3, 6), dtype=np.int16)
        zero[:, credit.PAIR] = 7
        zero[:, credit.TOTAL] = 5
        for kind in ("split", "shared"):
            s = credit.score(kind, np.full(3, 1/3), np.arange(3), zero)
            np.testing.assert_array_equal(s, 0.)

    def check_unbiased(self, obs):
        for p in map(np.array, ([.9, .05, .05], [.475, .05, .475], [1/3]*3)):
            for kind in credit.WEIGHTED:
                s = credit.score(kind, p, np.arange(3), obs)
                expected = p @ s
                truth = obs[:, credit.TOTAL]
                np.testing.assert_allclose(expected-expected[0], truth-truth[0], atol=1e-12)

    def test_different_balances_with_the_same_answers(self):
        same = np.ones((1, 3, 1))
        slow = np.arange(3).reshape(1, 3, 1)
        trace = [(same, None, slow, same)] * TICKS
        obs = credit.records(trace, (1,))[0]
        np.testing.assert_array_equal(obs[:, credit.LENGTH], 0)
        self.check_unbiased(obs)

    def test_exploration_and_rolling_window(self):
        p = credit.draw(np.array([[0, 0, 0], [0, 1, 0], [2, 1, 0]]),
                        np.zeros((3, 4)))[1]
        np.testing.assert_allclose(p, [[1/3]*3, [.475, .05, .475], [.05, .05, .9]])
        u, obs = self.example()
        for kind in credit.WEIGHTED:
            played = credit.player(kind, obs, u, span=8)
            for i, row in enumerate(played):
                scores = []
                for t, cap in enumerate(row):
                    totals = sum(scores[-8:], np.zeros(3))
                    tied = np.flatnonzero(totals < totals.min()+1e-9)
                    best = max(tied, key=lambda j: u[i, t, j])
                    offset = 0 if u[i, t, 3] < .9 else (1 if u[i, t, 3] < .95 else 2)
                    self.assertEqual(cap, (best+offset) % 3)
                    p = np.full(3, .05)
                    p[tied] += .85/len(tied)
                    scores.append(credit.score(kind, p, cap, obs[i, t, cap]))

    def example(self):
        rng = np.random.default_rng(905)
        data = credit.environments(rng, credit.regimes(4, "changeable-first", block=25))
        history = [3, 2, 4, 2, 2, 1, 0, 1, 16]
        trace = []
        b, _ = credit.outcomes("run", history, [*history[:6], 1], data, trace=trace)
        return rng.random(b.shape), credit.records(trace, b.shape[:2])

    def test_unobserved_paths_and_future_cannot_change_choices(self):
        u, obs = self.example()
        for kind in credit.WEIGHTED:
            played = credit.player(kind, obs, u)
            keep = played[..., None] == np.arange(3)
            altered = np.where(keep[..., None], obs, np.roll(obs, 1, axis=1))
            np.testing.assert_array_equal(credit.player(kind, altered, u), played)
            altered[:, 30:] = obs[:, :45]
            np.testing.assert_array_equal(credit.player(kind, altered, u)[:, :31], played[:, :31])

    def test_saved_tables_and_fixed_comparisons(self):
        from compare_credit import diagnostic, fixed_by_spell
        from compare_lifetime import benchmarks, paired, summaries

        table = summaries(credit.ROOT / "lifetime-credit-scores.csv")
        probes = summaries(credit.ROOT / "lifetime-credit-probe.csv")
        for fast in credit.FAST:
            for scenario in ("ordered", "balanced", "shuffled"):
                d = paired(table, fast, scenario, credit.PLAYERS)
                costs = fixed_by_spell(d)
                np.testing.assert_allclose((costs["quiet_kl"]+costs["changeable_kl"])/2,
                                           benchmarks(d)[0], atol=1e-8)
                for v in diagnostic(probes, fast, scenario).values():
                    np.testing.assert_allclose(v["split_jobs"],
                                               (v["quiet_split"]+v["changeable_split"])/2)
                    self.assertTrue((v["counted_ticks"] <= v["split_jobs"]).all())
                    self.assertTrue((v["mse"] >= 0).all())
            for order in credit.ORDERS:
                for k in credit.FIXED:
                    for field in ("kl", "quiet_kl", "changeable_kl", "misses"):
                        np.testing.assert_allclose(table[fast, "ordered", k, order][field],
                                                   table[fast, "shuffled", k, order][field])

    def test_uniform_probe_uses_future_only_for_evaluation(self):
        # Each cap is drawn 16 times in 48 trials. All three paths split into
        # singletons after a common beginning with four misses.
        obs = np.zeros((1, 384, 3, 6), dtype=np.int16)
        obs[..., credit.PAIR] = 7
        obs[..., credit.LENGTH] = 6
        obs[..., credit.TOTAL] = [6, 4, 5]
        obs[..., credit.TAIL] = [2, 0, 1]
        obs[..., credit.SOLO] = [18, -6, 6]
        u = np.tile(np.eye(3, 4), (128, 1))[None, ...]
        losses = np.zeros((1, 384, 4))
        losses.reshape(3, 128, 4)[:, 48:] = [6, 0, 3, 9]
        for kind, mse, saving in credit.probe(obs, losses, u):
            self.assertAlmostEqual(mse, 0.)
            self.assertAlmostEqual(saving, 3.)


if __name__ == "__main__":
    unittest.main()
