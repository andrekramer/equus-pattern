"""Paired estimates across hands. Positive savings favour the live selector."""

import argparse
from pathlib import Path

import numpy as np

from compare_lifetime import benchmarks, interval, paired, summaries
from evaluate_confidence import FAST, FIXED, ORDERS, PLAYERS, ROOT
from train_confidence import load_tables


def read(folder=ROOT):
    return (summaries(folder / "confidence-scores.csv"),
            summaries(folder / "confidence-doubts.csv"))


def analysis(scores, doubts, fast, scenario):
    methods = paired(scores, fast, scenario, PLAYERS)
    a, b = [doubts[fast, scenario, "live", o] for o in ORDERS]
    facts = {k: (a[k]+b[k])/2 for k in a}
    fixed, informed = benchmarks(methods)
    costs = np.stack([methods[k]["kl"] for k in FIXED[:3]])
    winners = costs == fixed
    # Use the same hindsight winner throughout both orders, averaging ties.
    reference = {field: np.average([methods[k][field] for k in FIXED[:3]],
                                  axis=0, weights=winners)
                 for field in methods["live"] if field.endswith("kl")}
    costs = {k: methods[k]["kl"] for k in PLAYERS}
    costs.update(fixed=fixed, informed=informed, better_span=np.minimum(costs["long"], costs["short"]))
    return methods, costs, reference, facts


def report(folder):
    scores, doubts = read(folder)
    tables = load_tables(folder / "confidence-tables.csv")
    for fast in FAST:
        print("\n", fast, "recommendation counts for low, middle, high, pooled")
        for row in tables[fast].T:
            print(np.bincount(row, minlength=3))
        lo, _, hi, _ = tables[fast].T
        print("Hands varying by reading", np.any(tables[fast][:, :3] != lo[:, None], axis=1).sum())
        print("high prescribes less, same, more than low", (lo > hi).sum(), (lo == hi).sum(),
              (lo < hi).sum())
        for scenario in ("ordered", "shuffled", "balanced"):
            methods, costs, ref, facts = analysis(scores, doubts, fast, scenario)
            live = methods["live"]
            print("\n", fast, scenario, "cost, savings by live, fraction reversing twice")
            for name, cost in costs.items():
                both = f'{methods[name]["both"].mean():.5f}' if name in methods else ""
                print(f"{name:12} {cost.mean():.5f}", interval(cost-live["kl"]), both)
            print("Hands beating the best fixed", (costs["fixed"]-live["kl"] > 1e-8).sum())
            for name in ("long", "short", "ten", "two"):
                print(name, "saving vs fixed", interval(costs["fixed"]-costs[name]))
            print("Shifts", interval(live["rise"]), interval(live["fall"]))
            print("Disputes and overrides", facts["dispute"].mean(), facts["override"].mean())
            d, o = facts["dispute"].mean(), facts["override"].mean()
            wd, wo = facts["worse_dispute"].mean(), facts["worse_override"].mean()
            print("Short when disputed, worse, better", o/d, wo/wd, (o-wo)/(d-wd))
            trial, td = facts["trial"].mean(), facts["trial_dispute"].mean()
            print("Trial rate overall, agreement, dispute", trial, (trial-td)/(1-d), td/d)
            print("Current exploration cost", interval(live["kl"]-facts["preferred_kl"]))
            print("Preferred saving vs fixed", interval(ref["kl"]-facts["preferred_kl"]))
            print("Override timing saving", interval(facts["placed_kl"]-facts["preferred_kl"]))
            if scenario == "ordered":
                for key in ("quiet_kl", "changeable_kl", "rise_first_kl", "rise_last_kl",
                            "fall_first_kl", "fall_last_kl"):
                    print(key, "live, fixed, saving", f'{live[key].mean():.5f}',
                          f'{ref[key].mean():.5f}', interval(ref[key]-live[key]))
                for order in ORDERS:
                    v = scores[fast, scenario, "live", order]
                    print(order, "cost, both, cap at end of spells",
                          *(round(float(v[k].mean()), 5) for k in
                            ("kl", "both", "late1", "late2", "late3")))
                shuffled = paired(scores, fast, "shuffled", PLAYERS)["live"]
                print("Extra fraction reversing twice vs shuffled",
                      interval(live["both"]-shuffled["both"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=ROOT)
    report(parser.parse_args().folder)
