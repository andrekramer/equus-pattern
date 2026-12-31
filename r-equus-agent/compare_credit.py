"""Compare credit quality and actual costs, paired by lifetime training seed."""

import argparse
from pathlib import Path

import numpy as np

from compare_lifetime import benchmarks, interval, paired, summaries
from evaluate_credit import FAST, FIXED, ORDERS, PLAYERS, ROOT, WEIGHTED


def diagnostic(data, fast, scenario):
    result = {}
    for kind in WEIGHTED:
        a, b = [data[fast, scenario, kind, order] for order in ORDERS]
        v = {k: (a[k]+b[k])/2 for k in a}
        # The first and last spells outnumber the middle spell two to one.
        v["quiet_split"] = (2*a["quiet_split"]+b["quiet_split"])/3
        v["changeable_split"] = (a["changeable_split"]+2*b["changeable_split"])/3
        result[kind] = v
    return result


def fixed_by_spell(results):
    """Post hoc breakdown. Hold one winning cap fixed across both spells."""
    costs = np.stack([results[k]["kl"] for k in FIXED[:3]])
    winners = costs == costs.min(axis=0)
    return {field: np.average([results[k][field] for k in FIXED[:3]], axis=0, weights=winners)
            for field in ("quiet_kl", "changeable_kl")}


def means(row, *fields):
    return " ".join(f"{k} {row[k].mean():.6f}" for k in fields)


def report(folder):
    scores = summaries(folder / "lifetime-credit-scores.csv")
    tests = summaries(folder / "lifetime-credit-probe.csv")
    for fast in FAST:
        for scenario in ("ordered", "shuffled", "balanced"):
            print("\n", fast, scenario)
            test = diagnostic(tests, fast, scenario)
            shared = test["shared"]
            print("Hands without a split", int((shared["split_jobs"] == 0).sum()))
            print(means(shared, "split_jobs", "quiet_split", "changeable_split", "counted_ticks"))
            for label, v in test.items():
                print(label, means(v, "mse", "saving"))
                if label != "shared":
                    print("  shared MSE reduction", interval(v["mse"]-shared["mse"]),
                          "extra saving", interval(shared["saving"]-v["saving"]))
            results = paired(scores, fast, scenario, PLAYERS)
            fixed, informed = benchmarks(results)
            print("Fixed per seed, by spell", fixed.mean(), informed.mean())
            s = results["shared"]
            for label, v in results.items():
                print(label, means(v, "kl", "both", "rise", "fall"),
                      f'timing {(v["random_placement"]-v["kl"]).mean():+.6f}')
                if label != "shared":
                    print("  shared saving", interval(v["kl"]-s["kl"]))
            print("Shared vs best fixed", interval(fixed-s["kl"]))
            print("Shared timing", interval(s["random_placement"]-s["kl"]))
            print("Shared shifts", interval(s["rise"]), interval(s["fall"]))
            print("Trial saving from dropping prefix",
                  interval(results["recent48"]["kl"]-results["tail_mean"]["kl"]))
            if scenario == "ordered":
                by_spell = fixed_by_spell(results)
                for field, benchmark in by_spell.items():
                    print(field, "fixed", benchmark.mean(),
                          "shared excess", interval(s[field]-benchmark),
                          "saving vs trial", interval(results["recent48"][field]-s[field]))
                print("Cost of the mix", interval(s["random_placement"]-fixed))
                shuffle = paired(scores, fast, "shuffled", PLAYERS)["shared"]
                print("Extra reversals vs shuffled", interval(s["both"]-shuffle["both"]))
                print("Extra reversals vs original", interval(s["both"]-results["recent48"]["both"]))
                for order in ORDERS:
                    for label in ("shared", "whole", "recent48"):
                        print(order, label, means(scores[fast, scenario, label, order],
                                                  "kl", "both", "late1", "late2", "late3"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=ROOT)
    report(parser.parse_args().folder)
