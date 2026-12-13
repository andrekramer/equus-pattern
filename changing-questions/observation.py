"""Audit Reflect's paired verdicts before and after an independent truth report."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from reflect import F, R, OTHER, reconstruct, sign, wrong

# W is a source reversal in Reflect's state notation. S is a sensor inversion.
CAUSES = ("W", "S")
UNCHANGED = ("U", None)


def differences(planner, recheck):
    """Sparse time-indexed differences in confident claims, computed without truth."""
    events = {}
    for step, (a, b) in enumerate(zip(planner, recheck), 1):
        for index, cause in enumerate(CAUSES, 1):
            delta = int(a["posterior"][index] >= .9) - int(b["posterior"][index] >= .9)
            if delta:
                events[step, cause] = delta
    return events


def gaps(events, steps):
    """Planner minus recheck wrong counts for every single-change schedule."""
    total = sum(events.values())
    result = {UNCHANGED: total}
    for cause in CAUSES:
        gap = total
        for t in range(steps, 0, -1):
            gap -= events.get((t, cause), 0)
            result[cause, t] = gap
    return result


def check_counts(planner, recheck, values):
    # Independent reference: apply the original wrong-cause rule to each policy.
    def counts(state):
        return [int(wrong(a["posterior"], state)) - int(wrong(b["posterior"], state))
                for a, b in zip(planner, recheck)]

    before = counts("U")
    assert values[UNCHANGED] == sum(before)
    for cause in CAUSES:
        after = counts(cause)
        for k in range(len(before)):
            assert values[cause, k+1] == sum(before[:k]) + sum(after[k:])


def verdict(values):
    low, high = sign(min(values)), sign(max(values))
    if low < 0 < high:
        return "conflict"
    if low < 0:
        return "planner_or_tie"
    if high > 0:
        return "recheck_or_tie"
    return "all_tied"


def compression(records, worlds):
    """Give the reviewer the same verified schedule for each pair being compared."""
    groups, actual = defaultdict(list), defaultdict(list)
    for i, (events, values) in records.items():
        totals = tuple(sum(d for (_, c), d in events.items() if c == cause) for cause in CAUSES)
        groups[totals].append(i)
        actual[totals, worlds[i]].append(values[worlds[i]])

    # Look for opposite strict verdicts after removing timing. Start with (0, 0)
    # for a simple witness, then by earliest onset and cause.
    schedules = sorted(records[0][1], key=lambda s: (s[1] or 0, s[0]))
    first = None
    conflicting = 0
    for totals in sorted(groups, key=lambda pair: (pair != (0, 0), pair)):
        for schedule in schedules:
            cases = [(records[i][1][schedule], i) for i in groups[totals]]
            if min(cases)[0] < 0 < max(cases)[0]:
                conflicting += 1
                if first is None:
                    examples = []
                    for score, i in (max(cases), min(cases)):
                        events, values = records[i]
                        examples.append(dict(episode=i, events=[(*k, v) for k, v in events.items()],
                                             reported_gap=score, original_schedule=worlds[i],
                                             original_gap=values[worlds[i]]))
                    first = dict(totals=totals, common_schedule=schedule, traces=examples)
                break
    return dict(distinct_totals=len(groups), totals_with_supported_conflict=conflicting,
                conflicts_using_only_original_schedules=sum(min(g) < 0 < max(g) for g in actual.values()),
                witness=first)


def run(root):
    records = {}

    def collect(i, traces):
        planner, recheck = traces[F], traces[R]
        events = differences(planner, recheck)
        values = gaps(events, len(planner))
        check_counts(planner, recheck, values)
        records[i] = events, values

    scores, worlds, digests = reconstruct(root / "reflect/final_round/results-v1", collect)
    previous = json.loads(Path(__file__).with_name("reflect.json").read_text())
    assert digests == previous["verified_inputs"]
    counts = {name: Counter() for name in ("wrong_steps", "penalty_1", "penalty_10")}
    changed = flips = 0
    for i, (_, values) in records.items():
        planner, recheck = scores[i, F], scores[i, R]
        assert len(values) == 201
        assert values[worlds[i]] == planner["wrong_cause_steps"] - recheck["wrong_cause_steps"]
        cause, onset = worlds[i]
        if onset is not None:
            changed += 1
            alternative = values[OTHER[cause], onset]
            assert alternative == planner["exchanged"] - recheck["exchanged"]
            flips += values[worlds[i]] * alternative < 0
        counts["wrong_steps"][verdict(values.values())] += 1
        # The reviewer needs held-out outcomes to supply the original charged loss.
        base = planner["charged_loss"] - recheck["charged_loss"]
        for cost in (1, 10):
            counts[f"penalty_{cost}"][verdict([base + cost*v for v in values.values()])] += 1
    assert (changed, flips) == (previous["changed_episodes"], previous["strict_wrong_step_flips"])
    return dict(verified_inputs=digests, paired_traces=len(records), schedules_per_trace=201,
                checked_counts=sum(len(v) for _, v in records.values()),
                nonzero_differences=sum(len(e) for e, _ in records.values()),
                original_onset_swaps=dict(changed=changed, conflicts=flips),
                without_truth_report=counts, with_truth_report=compression(records, worlds))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep all checks enabled")
    here = Path(__file__).resolve()
    path = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else here.parents[2]/"advaita-agent"
    print(json.dumps(run(path.resolve()), indent=2, sort_keys=True))
