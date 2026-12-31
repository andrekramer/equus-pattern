"""Learn the cap recommendations used by both memories. See adaptive-confidence-protocol.md."""

import csv
import sys

import numpy as np

from evaluate_credit import TOTAL, records, score
from evaluate_lifetime import ROOT, outcomes
from train_discount import FAST
from train_lifetime import SEEDS, environments, load_rules

SHORT, LONG = 12, 48
PRACTICE_LIVES, PRACTICE_JOBS = 128, 192
ROWS = ("low", "middle", "high", "pooled")
POOLED = 3


def reading(misses, count):
    """Bin the rate without rounding. No past jobs selects the pooled cap."""
    return np.where(count == 0, POOLED, np.where(misses <= count, 0,
                    np.where(2*misses >= 3*count, 2, 1)))


def past(bills, span):
    """Summarise the preceding jobs, excluding the current one."""
    prior = np.cumsum(bills, axis=1) - bills
    t = np.arange(bills.shape[1])
    return reading(prior-prior[:, np.maximum(0, t-span)], np.minimum(t, span))


def observations(fast, hand, fixed, data):
    trace = []
    b, k = outcomes(fast, hand, fixed, data, trace=trace)
    obs = records(trace, b.shape[:2])
    assert np.array_equal(obs[..., TOTAL], b[..., :3])
    return b, k, obs


def fit(seen, draws):
    """One shared score per actual draw. Neither hidden spells nor KL enter."""
    bills = seen[..., TOTAL]
    s = score("shared", np.full(3, 1/3), draws, seen)
    votes = np.zeros(4, dtype=int)
    sums = np.zeros((4, 3))
    for span in (SHORT, LONG):
        row = past(bills, span)
        for k in range(3):
            use = row == k
            votes[k] += use.sum()
            sums[k] += s[use].sum(axis=0)
    votes[POOLED] = bills.size
    sums[POOLED] = s.sum(axis=(0, 1))
    # Under uniform draws every score is an integer multiple of 1/8.
    selected = [np.lexsort((np.arange(3), sums[POOLED], x))[0] for x in sums]
    return votes, sums, np.array(selected)


def practice(fast, hand, fixed, seed):
    rng = np.random.default_rng([seed, 500])
    first = rng.random((PRACTICE_LIVES, 1)) < .5
    boundary = rng.integers(48, 145, size=first.shape)
    high = first ^ (np.arange(PRACTICE_JOBS) >= boundary)
    data = environments(rng, high)
    draws = rng.integers(3, size=high.shape)
    _, _, obs = observations(fast, hand, fixed, data)
    seen = np.take_along_axis(obs, draws[..., None, None], axis=2)[:, :, 0]
    return fit(seen, draws)


def load_tables(path=ROOT / "confidence-tables.csv"):
    maps = {fast: {} for fast in FAST}
    with path.open() as f:
        for row in csv.DictReader(f):
            k = maps[row["fast"]].setdefault(int(row["seed"]), {})
            assert row["reading"] not in k
            k[row["reading"]] = int(row["cap"])
    tables = {}
    for fast, mapping in maps.items():
        assert sorted(mapping) == list(SEEDS)
        table = np.array([[mapping[s][r] for r in ROWS] for s in SEEDS], dtype=np.int16)
        assert np.isin(table, [0, 1, 2]).all()
        tables[fast] = table
    return tables


def main():
    rules = load_rules()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("fast", "seed", "reading", "votes", "score0", "score1", "score2", "cap"))
    for fast in FAST:
        for i, seed in enumerate(SEEDS):
            v, s, choice = practice(fast, rules[fast, "history"][i], rules[fast, "fixed"][i], seed)
            for r, name in enumerate(ROWS):
                out.writerow((fast, seed, name, v[r], *s[r], choice[r]))


if __name__ == "__main__":
    main()
