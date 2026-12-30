"""Independent checks on what can reach Norm, its scores and the paired tests."""

import itertools
import unittest

import numpy as np

import compare_lifetime as analysis
import evaluate_lifetime as replay
import train_lifetime as train
from discount_exact import bill
from learn_norm import cost, miss_chance, start_at
from one_hand import probability
from price_four_way import Memory, move
from train_norm import STARTS, TARGETS


class Lifetime(unittest.TestCase):
    def test_laws_and_order(self):
        for order in replay.ORDERS:
            high = replay.regimes(32, order)
            self.assertTrue(np.array_equal(high[:, :128], high[:, 256:]))
            self.assertTrue(np.array_equal(high[:, :128], ~high[:, 128:256]))
            for law, frequency in (("75", .75), ("balanced", .5)):
                start, jobs, _, _ = train.environments(np.random.default_rng(18), high, law)
                swap = jobs[:, :, 0] != jobs[:, :, -1]
                self.assertFalse(swap[~high].any())
                self.assertAlmostEqual(swap[high].mean(), frequency, delta=.03)
                if law == "balanced":
                    aligned = jobs == (start != 0)[..., None]
                    np.testing.assert_allclose(aligned[high].mean(axis=0), .75, atol=.03)
        self.assertEqual(train.update(63, 12), 63)
        self.assertEqual(train.update(4, 0), 3)
        self.assertEqual(train.update(0, 12), 24)

    def test_all_caps_against_scalar_hand(self):
        rng = np.random.default_rng(655)
        data = train.environments(rng, replay.regimes(2, "quiet-first", block=5))
        start, jobs, cues, coins = data
        fixed = [5, 1, 6, 2, 2, -1, 1]
        history = [4, 2, 7, 1, 1, 2, 2, 0, 16]
        for fast, name in (("run", "balance"), ("momentum", "both")):
            misses, charges = replay.outcomes(fast, history, fixed, data)
            for i, j, index in itertools.product(range(2), range(15), range(4)):
                base, cap = (history, index) if index < 3 else (fixed, fixed[-1])
                rule = (*base[:6], cap, cap)
                s = Memory(start_at(STARTS[start[i, j]]).value)
                total, count = 0., 0
                for target, cue, coin in zip(jobs[i, j], cues[i, j], coins[i, j]):
                    moved, event = move(name, rule, s, "RB"[cue])
                    p, q = probability(moved.angle), TARGETS[target]
                    miss = coin < miss_chance(p, q)
                    s = bill(rule, moved, event, miss)
                    total += cost(p, q)
                    count += int(miss)
                self.assertEqual(misses[i, j, index], count)
                self.assertAlmostEqual(charges[i, j, index], total)

    def test_online_replay_matches_candidate_practice(self):
        data = train.practice(np.random.default_rng(123), 3)
        history = np.array([3, 2, 6, 1, 2, 1, 2, 0, 18])
        fixed = np.array([5, 1, 6, 2, 2, -1, 1])
        bills, _ = replay.outcomes("run", history, fixed, data)
        cap = replay.history_player(np.tile(history, (3, 1)), bills)
        trace = []
        total = train.practice_cost("balance", history[None, None, :],
                                    tuple(x[None] for x in data), trace)
        seen = np.take_along_axis(bills, cap[..., None], axis=-1)
        np.testing.assert_array_equal(cap, np.hstack([c for c, _ in trace]))
        self.assertEqual(total.item(), seen.sum())
        self.assertTrue((cap[:, 0] == 2).all())

    def test_hidden_outcomes_and_future_cannot_change_action(self):
        rng = np.random.default_rng(1313)
        b = rng.integers(13, size=(5, 64, 4), dtype=np.int16)
        u = rng.random((5, 64, 4))
        rule = np.tile([4, 1, 6, 2, 1, 2, 2, 0, 19], (5, 1))
        for player in (lambda x: replay.history_player(rule, x),
                       lambda x: replay.trial_player(x, u, 8),
                       lambda x: replay.trial_player(x, u, None)):
            original = player(b)
            hidden = 12-b
            np.put_along_axis(hidden, original[..., None],
                              np.take_along_axis(b, original[..., None], axis=2), axis=2)
            np.testing.assert_array_equal(player(hidden), original)
            hidden[:, 30:] = 12-b[:, 30:]
            np.testing.assert_array_equal(player(hidden)[:, :31], original[:, :31])

    def test_trial_window_and_exploration(self):
        rng = np.random.default_rng(815)
        b = rng.integers(13, size=(6, 160, 4))
        u = rng.random(b.shape)
        for span in (48, 144, None):
            result = replay.trial_player(b, u, span)
            for i, row in enumerate(result):
                played = []
                for t, action in enumerate(row):
                    records = played[-span:] if span else played
                    means = []
                    for c in range(3):
                        values = [v for k, v in records if k == c]
                        means.append(sum(values)/len(values) if values else -1.)
                    best = min(means)
                    want = max((j for j, x in enumerate(means) if x == best),
                               key=lambda j: u[i, t, j])
                    if best >= 0 and u[i, t, 3] >= .9:
                        want = (want + (1 if u[i, t, 3] < .95 else 2)) % 3
                    self.assertEqual(action, want)
                    played.append((action, b[i, t, action]))

    def test_permutation_price(self):
        rng = np.random.default_rng(32)
        losses = rng.random((1, 5, 4))
        choices = np.array([[0, 1, 0, 0, 2]])
        brute = np.mean([losses[0, range(5), c].mean()
                         for c in itertools.permutations(choices[0])])
        self.assertAlmostEqual(replay.random_placement(choices, losses)[0], brute)

    def test_archive_and_shuffled_fixed_choices(self):
        data = analysis.summaries()
        for fast in train.FAST:
            for order in replay.ORDERS:
                for player in replay.FIXED:
                    a = data[fast, "ordered", player, order]
                    b = data[fast, "shuffled", player, order]
                    for field in ("kl", "misses", "quiet_kl", "changeable_kl"):
                        np.testing.assert_allclose(a[field], b[field], rtol=1e-9)
                    self.assertFalse(a["switched"].any())
                    self.assertFalse(a["both"].any())
            for scenario in ("ordered", "balanced", "shuffled"):
                summary = analysis.paired(data, fast, scenario)
                fixed, informed = analysis.benchmarks(summary)
                self.assertTrue(np.all(informed <= fixed + 1e-8))


if __name__ == "__main__":
    unittest.main()
