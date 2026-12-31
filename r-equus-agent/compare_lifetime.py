"""Paired estimates across 64 independent searches, with equal weight for both orders."""

import csv
from collections import defaultdict
from math import sqrt

import numpy as np

from evaluate_lifetime import ADAPTIVE, FAST, FIXED, ORDERS, ROOT, SEEDS
from train_lifetime import load_rules


def summaries(path=ROOT / "lifetime-scores.csv"):
    cells = defaultdict(dict)
    with path.open() as f:
        for row in csv.DictReader(f):
            key = row["fast"], row["scenario"], row["player"], row["order"]
            seed = int(row["seed"])
            assert seed not in cells[key]
            cells[key][seed] = row
    result = {}
    for key, group in cells.items():
        assert sorted(group) == list(SEEDS)
        result[key] = {k: np.array([float(group[s][k]) for s in SEEDS])
                       for k in list(group[SEEDS[0]])[5:]}
    return result


def paired(data, fast, scenario, players=(*ADAPTIVE, *FIXED)):
    combined = {}
    for player in players:
        a, b = [data[fast, scenario, player, order] for order in ORDERS]
        combined[player] = {k: (a[k]+b[k])/2 for k in a}
        # The two orders have opposite 2:1 imbalances. Pool by actual exposure.
        combined[player]["quiet_kl"] = (2*a["quiet_kl"]+b["quiet_kl"])/3
        combined[player]["changeable_kl"] = (a["changeable_kl"]+2*b["changeable_kl"])/3
        assert np.allclose(combined[player]["kl"], (combined[player]["quiet_kl"]
                           + combined[player]["changeable_kl"])/2, atol=1e-8, rtol=0.)
    return combined


def benchmarks(results):
    def best(field):
        return np.min([results[k][field] for k in FIXED[:3]], axis=0)
    return best("kl"), (best("quiet_kl") + best("changeable_kl"))/2


def interval(x):
    m = x.mean()
    width = 2 * x.std(ddof=1) / sqrt(len(x))
    return f"{m:+.5f} [{m-width:+.5f}, {m+width:+.5f}]"


def main():
    rules = load_rules()
    data = summaries()
    for fast in FAST:
        lo, hi = rules[fast, "history"][:, 6:8].T
        print(fast, "less, same, more after high score", *(int(x.sum()) for x in
                                                          (hi < lo, hi == lo, hi > lo)))
        for scenario in ("ordered", "shuffled", "balanced"):
            d = paired(data, fast, scenario)
            fixed, regime = benchmarks(d)
            print(scenario, "always 0/1/2, retrained, individual hindsight, by regime",
                  *(round(float(d[k]["kl"].mean()), 5) for k in FIXED),
                  round(float(fixed.mean()), 5), round(float(regime.mean()), 5))
            print("Possible saving by regime", interval(fixed-regime))
            for k in ADAPTIVE:
                v = d[k]
                print(k, "cost, both, any", *(round(float(v[x].mean()), 5)
                                             for x in ("kl", "both", "switched")))
                print("  after rise", interval(v["rise"]), "after fall", interval(v["fall"]))
                print("  saved vs individual fixed", interval(fixed-v["kl"]),
                      "vs retrained", interval(d["trained"]["kl"]-v["kl"]))
                print("  timing saving", interval(v["random_placement"]-v["kl"]),
                      "cost of mix vs fixed", interval(v["random_placement"]-fixed))
                if scenario == "ordered":
                    random = paired(data, fast, "shuffled")[k]
                    print("  extra fraction reversing twice vs shuffled", interval(v["both"]-random["both"]))
                    print("  savings vs shuffled", interval(random["kl"]-v["kl"]),
                          "vs all jobs", interval(d["all"]["kl"]-v["kl"]))
                    print("  seeds moving both ways", int(((v["rise"] < 0) & (v["fall"] > 0)).sum()),
                          "beating individual fixed", int((fixed > v["kl"]+1e-8).sum()))
                    for o in ORDERS:
                        r = data[fast, scenario, k, o]
                        print(" ", o, "cost, both, early/late", *(round(float(r[x].mean()), 5)
                              for x in ("kl", "both", "early1", "late1", "early2", "late2",
                                        "early3", "late3")))


if __name__ == "__main__":
    main()
