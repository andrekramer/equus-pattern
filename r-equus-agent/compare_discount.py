"""Summaries and paired comparisons for the hidden-change practice experiment."""

import csv
from collections import defaultdict

import numpy as np

from train_discount import FAST, LAWS, METHODS, ROOT, SEEDS, winners


def load(which):
    with (ROOT / f"discount-{which}.csv").open() as f:
        return list(csv.DictReader(f))


def paired(which):
    tables = defaultdict(dict)
    for r in load(which):
        key = r["fast"], r.get("method", "separate"), r["practice"]
        seed = int(r["seed"])
        assert seed not in tables[key]
        tables[key][seed] = r
    for key, rows in tables.items():
        assert sorted(rows) == list(SEEDS)
        tables[key] = {k: np.array([float(rows[s][k]) for s in SEEDS])
                       for k in rows[SEEDS[0]] if k not in ("fast", "method", "seed", "practice")}
    return dict(tables)


def interval(difference):
    mean = difference.mean()
    width = 2 * difference.std(ddof=1) / np.sqrt(len(difference))
    return f"{mean:+.5f} [{mean-width:+.5f}, {mean+width:+.5f}]"


def policy_counts(fast, rules, probes):
    print("Practice | common caps 0/1/2 | separate lower after miss, both zero, "
          "immediate, positive gain | reached, threshold down/up, extra/fewer releases | changed fraction")
    for p in LAWS:
        common = rules[fast, "common", p]
        g = rules[fast, "separate", p]
        r = probes[fast, "separate", p]
        print(p, np.bincount(common[:, 6], minlength=3).tolist(),
              int(sum(g[:, 7] < g[:, 6])), int(sum(g[:, 6] + g[:, 7] == 0)),
              int(sum(g[:, 0] <= (1 if fast == "run" else 3))), int(sum(g[:, 4] > 0)),
              *(int(r[k].sum()) for k in ("reach", "lower", "higher", "extra", "fewer")),
              f"{r['changed'].mean():.5f}")
    gap = []
    for p in ("0", "75"):
        g = rules[fast, "separate", p]
        gap.append((g[:, 7] < g[:, 6]).astype(float))
    print("Lower miss cap fraction, 75 minus 0", interval(gap[1]-gap[0]))


def costs(fast, test):
    print("Matched practice | latest, original, common, separate, tied, restored")
    for p in LAWS:
        x = {m: test[fast, m, p]["test_"+p] for m in (*METHODS, "tied", "restored")}
        print(p, *(f"{v.mean():.5f}" for v in x.values()))
        for ref, model in (("original", "separate"), ("original", "common"),
                           ("common", "separate"), ("tied", "separate"), ("restored", "common")):
            print(" ", ref, "minus", model, interval(x[ref] - x[model]))
    print("Transfer, separate. Test columns", *LAWS)
    for p in LAWS:
        x = test[fast, "separate", p]
        print(p, *(f"{x['test_'+k].mean():.5f}" for k in LAWS))
    for p in ("0", "75", "balanced"):
        score = [test[fast, "separate", law]["test_"+p] for law in ("0", "75")]
        print("Test", p, "75 minus 0", interval(score[1]-score[0]))


def transfer(fast, forks, rare):
    print("At 60 | practice, survival, quiet KL, kept, steady KL, delay, switch KL")
    fields = ("survival", "quiet", "kept", "steady", "delay", "switch")
    for p in LAWS:
        row = forks[fast, "separate", p]
        print(p, *(f"{row[k].mean():.6f}" for k in fields))
    for k in fields:
        baseline = forks[fast, "separate", "0"][k]
        high = forks[fast, "separate", "75"][k]
        control = forks[fast, "tied", "75"][k]
        print(k, "75 minus 0", interval(high-baseline), "tied minus separate", interval(control-high))
    for p in ("0", "75"):
        z = rare[fast, "separate", p]
        mass = z["common"].sum()
        print("Practice", p, "observed common", int(z["observed"].sum()),
              "survival", z["survival"].mean(), "common", z["common"].mean(),
              "conditional kept", z["kept_mass"].sum()/mass,
              "conditional delay", z["delay_mass"].sum()/mass)


def main():
    rules, probes = dict(winners()), paired("probes")
    test, forks, rare = paired("transfer"), paired("pairs"), paired("common")
    for fast in FAST:
        print(fast.upper())
        policy_counts(fast, rules, probes)
        costs(fast, test)
        transfer(fast, forks, rare)


if __name__ == "__main__":
    main()
