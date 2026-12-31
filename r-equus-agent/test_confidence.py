"""Checks for the adaptive-confidence experiment, including an independent replay."""

import csv
from fractions import Fraction
from itertools import permutations
import unittest

import numpy as np

import evaluate_confidence as replay
import train_confidence as train
from compare_lifetime import benchmarks, paired, summaries
from evaluate_credit import TOTAL, PAIR, JOINT, SOLO


def category(history):
    if not history:
        return 3
    if sum(history) <= len(history):
        return 0
    return 2 if 2*sum(history) >= 3*len(history) else 1


def scalar(kind, table, records, coins):
    """No ring buffer. Use exact rational differences and pairs of readings."""
    past = []
    delta = {}
    for row, u in zip(records, coins):
        a, b = category(past[-48:]), category(past[-12:])
        long, short = int(table[a]), int(table[b])
        key = () if kind == "single" else (a, b)
        prefer_short = kind == "short" or (kind != "long" and delta.get(key, 0) < 0)
        fav = short if prefer_short else long
        rival = ((fav+1) % 3 if short == long else long+short-fav)
        third = 3 - fav - rival
        if kind == "ten":
            odds = [90, 5, 5]
        elif kind == "two" or short == long:
            odds = [98, 1, 1]
        else:
            odds = [89, 10, 1]
        mass = dict(zip((fav, rival, third), odds))
        draw = fav if u < odds[0]/100 else rival if u < (100-odds[2])/100 else third
        yield draw, fav, long, short, b > a
        seen = row[draw]
        past.append(int(seen[TOTAL]))
        pair = [i for i in range(3) if (1 << i) & seen[PAIR]]

        def value(i):
            common = Fraction(100*int(seen[JOINT]), 12*sum(mass[j] for j in pair)) if i in pair else 0
            single = Fraction(100*int(seen[SOLO]), 12*mass[draw]) if i == draw else 0
            return common + single

        delta[key] = delta.get(key, 0) + value(short) - value(long)


class AdaptiveConfidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(190)
        shape = replay.regimes(8, "quiet-first", block=52)
        data = replay.environments(rng, shape)
        _, _, cls.obs = train.observations("run", [3, 1, 4, 2, 2, 1, 0, 1, 12],
                                          [3, 1, 4, 2, 2, 1, 0], data)
        cls.tables = np.tile([[2, 1, 0, 1], [1, 0, 2, 0]], (4, 1))
        cls.u = rng.random(shape.shape)

    def test_short_and_long_readings_exclude_today(self):
        b = self.obs[:, :, 0, TOTAL]
        for span in [12, 48]:
            expected = [[category(list(row[max(0, t-span):t])) for t in range(len(row))]
                        for row in b]
            np.testing.assert_array_equal(train.past(b, span), expected)
        np.testing.assert_array_equal(train.reading(np.array([12, 13, 17, 18]), 12), [0, 1, 1, 2])

    def test_practice_credits_both_views_of_one_draw(self):
        draws = np.array([[0, 1, 2]])
        seen = np.zeros((1, 3, 6), dtype=int)
        seen[..., TOTAL] = [0, 4, 2]
        seen[..., PAIR] = [7, 3, 7]
        seen[..., SOLO] = [-1, 0, 12]
        seen[..., JOINT] = [0, 8, 0]
        votes, sums, caps = train.fit(seen, draws)
        np.testing.assert_array_equal(votes, [2, 0, 2, 3])
        np.testing.assert_allclose(sums, [[2, 2, 0], [0, 0, 0], [0, 0, 6], [.75, 1, 3]])
        np.testing.assert_array_equal(caps, [2, 0, 0, 0])

    def test_probabilities_for_every_recommendation_pair(self):
        outcomes = (np.arange(100)+.5)/100
        for a in range(3):
            for b in range(3):
                for f in (a, b):
                    for kind in ("live", "two", "ten"):
                        d, p = replay.lottery(kind, *[np.full(100, k) for k in (a, b, f)], outcomes)
                        self.assertTrue((p >= .00999999).all())
                        np.testing.assert_allclose(p, np.broadcast_to(np.bincount(d)/100, p.shape))

    def test_choices_match_scalar_on_every_job(self):
        for kind in replay.SELECTORS:
            r = replay.run(kind, self.tables, self.obs, self.u)
            for i in range(len(self.obs)):
                expected = list(scalar(kind, self.tables[i], self.obs[i], self.u[i]))
                np.testing.assert_array_equal(np.stack(r, axis=-1)[i], expected)

    def test_hidden_or_future_reports_cannot_change_choice(self):
        for kind in replay.SELECTORS:
            r = replay.run(kind, self.tables, self.obs, self.u)
            observed = r.chosen[..., None] == np.arange(3)
            alt = np.where(observed[..., None], self.obs, np.roll(self.obs, 5, axis=1))
            np.testing.assert_array_equal(replay.run(kind, self.tables, alt, self.u), r)
            alt[:, 60:] = self.obs[:, :96]
            later = replay.run(kind, self.tables, alt, self.u)
            for x, y in zip(r, later):
                np.testing.assert_array_equal(x[:, :61], y[:, :61])

    def test_override_placement_by_enumeration(self):
        k = np.array([[[1., 5., 2.], [7., 4., 5.], [6., 1., 9.], [8., 4., 3.]]])
        long = np.array([[1, 0, 2, 1]])
        short = np.array([[0, 0, 1, 2]])
        fav = np.array([[0, 0, 2, 2]])
        r = replay.Run(fav, fav, long, short, short < long)
        values = []
        for a, b, c in permutations([0, 1, 1]):
            caps = np.where([a, 0, b, c], short, long)[0]
            values.append(k[0, range(4), caps].mean())
        np.testing.assert_allclose(replay.placed_cost(r, k), np.mean(values))

    def test_first_override_in_the_worked_example(self):
        rng = np.random.default_rng([840000, 600])
        high = replay.regimes(replay.LIVES, "quiet-first")
        data = replay.environments(rng, high)
        u = rng.random((*high.shape, 4))
        rules = replay.load_rules()
        start = [x[:1, :26] for x in data]
        _, _, obs = train.observations("run", rules["run", "history"][0],
                                       rules["run", "fixed"][0], start)
        table = train.load_tables()["run"][:1]
        r = replay.run("live", table, obs, u[:1, :26, 3])
        np.testing.assert_array_equal(table[0], [1, 0, 0, 0])
        np.testing.assert_array_equal(np.flatnonzero(r.long != r.short)+1, [20, 24, 25, 26])
        np.testing.assert_array_equal(np.flatnonzero(r.long != r.preferred)+1, [26])
        np.testing.assert_array_equal(r.chosen[0, 24:26], [0, 1])
        np.testing.assert_array_equal(obs[0, 24, 0], [1, 1, 7, 7, 0, 5])
        bills = replay.selected(obs[..., TOTAL], r.chosen)[0]
        self.assertEqual((bills[:24].sum(), bills[12:24].sum()), (30, 11))
        self.assertEqual((bills[:25].sum(), bills[13:25].sum()), (31, 8))

    def test_time_after_both_directions(self):
        for order in replay.ORDERS:
            high = replay.regimes(1, order)[0]
            splits = dict(replay.phases(order))
            self.assertEqual(list(splits), ["rise_first", "rise_last", "fall_first", "fall_last"])
            for name, section in splits.items():
                self.assertEqual(high[section].size, 48 if name.endswith("first") else 80)
                self.assertTrue((high[section] == name.startswith("rise")).all())

    def test_saved_results_and_change_labels(self):
        scores = summaries(replay.ROOT / "confidence-scores.csv")
        facts = summaries(replay.ROOT / "confidence-doubts.csv")
        tables = train.load_tables()
        for fast in replay.FAST:
            for scenario in ("ordered", "balanced", "shuffled"):
                methods = paired(scores, fast, scenario, replay.PLAYERS)
                best, informed = benchmarks(methods)
                np.testing.assert_array_less(informed, best+1e-8)
                pooled = np.stack([methods[k]["kl"] for k in replay.FIXED[:3]])
                np.testing.assert_allclose(methods["pooled"]["kl"],
                                           pooled[tables[fast][:, 3], np.arange(len(replay.SEEDS))])
                for order in replay.ORDERS:
                    f = facts[fast, scenario, "live", order]
                    self.assertTrue((f["override"] <= f["dispute"]).all())
                    self.assertTrue((f["trial_dispute"] <= f["trial"]).all())
                    if scenario == "shuffled":
                        continue
                    # The middle spell has exactly one occurrence. Its two
                    # reported periods must reconstruct its complete cost.
                    rise = order == "quiet-first"
                    label = "rise" if rise else "fall"
                    for name in replay.PLAYERS:
                        row = scores[fast, scenario, name, order]
                        total = 48*row[label+"_first_kl"] + 80*row[label+"_last_kl"]
                        np.testing.assert_allclose(total/128, row["changeable_kl" if rise else "quiet_kl"],
                                                   atol=1e-8, rtol=0)
            for order in replay.ORDERS:
                for label in (*replay.FIXED, "pooled"):
                    for key in ("kl", "quiet_kl", "changeable_kl", "misses"):
                        np.testing.assert_allclose(scores[fast, "ordered", label, order][key],
                                                   scores[fast, "shuffled", label, order][key])

    def test_archived_calibration(self):
        with (replay.ROOT / "confidence-tables.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len(replay.SEEDS)*2*4)
        for t in range(0, len(rows), 4):
            group = rows[t:t+4]
            self.assertEqual([r["reading"] for r in group], list(train.ROWS))
            self.assertEqual(sum(int(r["votes"]) for r in group[:3]), 2*128*191)
            self.assertEqual(int(group[3]["votes"]), 128*192)
            for row in group:
                def key(i):
                    return float(row[f"score{i}"]), float(group[3][f"score{i}"]), i
                self.assertEqual(int(row["cap"]), min(range(3), key=key))


if __name__ == "__main__":
    unittest.main()
