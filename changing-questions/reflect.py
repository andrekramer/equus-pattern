"""Reconstruct and rescore fixed Reflect decisions. No policy is rerun."""
import csv
import gzip
import hashlib
import json
import math
from itertools import groupby, zip_longest
from pathlib import Path
from statistics import mean, stdev
import sys

COMPLETION = "completion.json"
POLICIES = ("adaptive", "adaptive_recheck", "future_value")
F, R = "future_value", "adaptive_recheck"
OTHER = {"W": "S", "S": "W", "U": "U"}
EPS = 1e-10


def wrong(belief, state):
    _, world, sensor = belief
    return (world >= .9 and state != "W") or (sensor >= .9 and state != "S")


def score(rows, world):
    loss = probes = mistakes = exchanged = 0
    for step, (r, w) in enumerate(zip(rows, world), 1):
        assert r["step"] == w["step"] == step
        assert r["observed"] == w[r["action"]]
        assert r["action"] in ("ordinary", "calibration")
        q = r["physical_forecast"]
        loss -= math.log2(q if w["held_out"] else 1-q)
        probes += r["action"] == "calibration"
        mistakes += wrong(r["posterior"], w["state"])
        exchanged += wrong(r["posterior"], OTHER[w["state"]])
    return dict(cumulative_loss=loss, probes=probes, charged_loss=loss+.25*probes,
                wrong_cause_steps=mistakes, exchanged=exchanged)


def reconstruct(folder, visit_traces=None):
    """Optionally expose each checked main episode's policy traces without truth labels."""
    digests = json.loads((folder / COMPLETION).read_text())["artifacts"]
    inputs = ("main-metrics.csv", "worlds.jsonl.gz", "traces.jsonl.gz")
    for name in inputs:
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digests[name]:
            raise ValueError("Altered archive: " + name)
    checks = {}
    with (folder / inputs[0]).open() as fp:
        for row in csv.DictReader(fp):
            key = int(row["episode"]), row["policy"]
            assert key not in checks
            checks[key] = row
    expected = {(i, p) for i in range(1000) for p in POLICIES}
    assert set(checks) == expected
    scores, worlds = {}, {}
    # Only one episode of step-level evidence needs to be resident at a time.
    def episodes(stream):
        return groupby(map(json.loads, stream), key=lambda r: r["episode"])

    with gzip.open(folder / inputs[1], "rt") as ws, gzip.open(folder / inputs[2], "rt") as ts:
        for (i, world_rows), (j, trace_rows) in zip_longest(episodes(ws), episodes(ts)):
            assert i == j == len(worlds)
            world = list(world_rows)
            onset = next((w["step"] for w in world if w["state"] != "U"), None)
            worlds[i] = (world[-1]["state"], onset)
            traces = {}
            for policy, group in groupby((r for r in trace_rows if r["phase"] == "main"),
                                         key=lambda r: r["policy"]):
                key = i, policy
                rows = list(group)
                assert key not in scores and len(world) == len(rows) == 100
                result = score(rows, world)
                for metric in ("cumulative_loss", "charged_loss", "wrong_cause_steps", "probes"):
                    assert abs(result[metric] - float(checks[key][metric])) <= EPS
                scores[key] = result
                traces[policy] = rows
            if visit_traces is not None:
                visit_traces(i, traces)
    assert scores.keys() == expected and len(worlds) == 1000
    return scores, worlds, {name: digests[name] for name in inputs}


def sign(x):
    return int(x > EPS) - int(x < -EPS)


def compare(diffs, base):
    average = mean(diffs)
    radius = 1.96 * stdev(diffs) / math.sqrt(len(diffs))
    return dict(mean=average, interval=[average-radius, average+radius],
                favour_planner=sum(sign(d) == -1 for d in diffs),
                favour_recheck=sum(sign(d) == 1 for d in diffs),
                ties=sum(sign(d) == 0 for d in diffs),
                reversed_vs_original=sum(sign(x)*sign(y) == -1 for x,y in zip(diffs,base)))


def run(root):
    scores, worlds, digests = reconstruct(root / "reflect/final_round/results-v1")
    policies = {}
    for p in POLICIES:
        policies[p] = {k: mean(scores[i,p][k] for i in worlds)
                       for k in ("cumulative_loss", "probes", "charged_loss", "wrong_cause_steps")}

    def difference(i, key):
        return scores[i,F][key] - scores[i,R][key]

    base = [difference(i, "charged_loss") for i in worlds]
    errors = [difference(i, "wrong_cause_steps") for i in worlds]
    deltas = dict(original=compare(base, base), wrong_steps=compare(errors, base))
    for cost in (1, 10):
        deltas["penalty_" + str(cost)] = compare([x+cost*y for x,y in zip(base,errors)], base)
    free = [difference(i, "cumulative_loss") for i in worlds]
    deltas["no_probe_charge"] = compare(free, base)
    crossing = -mean(base)/mean(errors) if mean(errors) else None
    changed = [i for i in sorted(worlds) if worlds[i][0] != "U"]
    flips = [i for i in changed if difference(i, "wrong_cause_steps")*difference(i, "exchanged") < 0]
    first = None
    if flips:
        i = flips[0]
        first = dict(episode=i, cause=worlds[i][0],
                     onset=worlds[i][1],
                     planner=scores[i,F], recheck=scores[i,R])
    return dict(verified_inputs=digests, episodes=len(worlds), decisions=len(scores)*100,
                policy_means=policies, planner_minus_recheck=deltas, crossing=crossing,
                changed_episodes=len(changed), strict_wrong_step_flips=len(flips), first_flip=first)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep all checks enabled")
    here = Path(__file__).resolve()
    path = Path(sys.argv[1]).expanduser() if len(sys.argv)>1 else here.parents[2]/"advaita-agent"
    print(json.dumps(run(path.resolve()), indent=2, sort_keys=True))
