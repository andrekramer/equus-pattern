"""Check the two delayed questions on Advaita's archived, fixed-cell states.

Run with python3 -B response_check.py /path/to/advaita-agent
Uses the standard library and Advaita at d55ec75865b5311c1337d99374faae5e90cc322f.
Based on the tick-640 reconstruction in Equus changing-questions/native.py
(ecba0ce08412b0e68bd7c19816fac0285506ad3d). No files in either checkout change.
"""
import gzip
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

HASH = "42a593574c84051cf51a5a9567dc20697a8dcf98b770bc440924c2f8f896a883"
GAP, K, EPS = 64, 20, 1e-10
R, T = 2 ** (-GAP / 64), 2 ** (-GAP / 1024)


def margin(bank):
    return (2 * (bank["direction"] or 0) - 1) * bank["strength"]


def signed(x):
    return (x > EPS) - (x < -EPS)


def response(state, channel, choice, end, label):
    """Use one branch per possible label. The native observe decays before adding."""
    twin = type(state).restore(state.checkpoint())
    x, a = choice["x"], choice["a"]
    labels = [0, 0, 0]
    labels[channel] = label
    pre = twin.observe(end, dict(x=x, a=a, local=labels[:2], y=labels[2]))[channel]
    info = twin.inspect_cell(channel, x, a)
    assert info["binding"] == choice["selected"]
    return pre, info["probability"]


def analyse(state, channel, choice):
    info = state.inspect_cell(channel, choice["x"], choice["a"])
    assert info["binding"] == choice["selected"] and info["command"] is None
    assert (info["fast_half_life"], info["slow_half_life"]) == (64, 1024)
    fast, slow = info["fast"], info["slow"]
    f, s = margin(fast), margin(slow)
    F, S = fast["strength"], slow["strength"]
    mass = F + S
    assert F + EPS >= abs(f) and S + EPS >= abs(s)
    assert abs(info["probability"] - (0.5 + (f+s)/(2*(2+mass)))) < EPS
    return f, s, F, S, info["probability"]


def check(root):
    data = root / "results/cell-duration-confirmation-v1/cases.jsonl.gz"
    assert hashlib.sha256(data.read_bytes()).hexdigest() == HASH
    sys.path[:0] = [str(root), str(root / "experiments")]
    import direction_strength_trial as trial
    from advaita.direction_strength import DirectionStrengthLearner
    from advaita.structural import StructuralLearner

    paths = defaultdict(list)
    with gzip.open(data, "rt") as source:
        for case in map(json.loads, source):
            paths[case["seed"], case["history"], case["proposal"]].append(
                (case["target"], case["decision"], case["branches"]["none"]["predictions"][0]))
    assert len(paths) == 120
    distinct, checkpoints = {}, set()
    for (seed, history, proposal), cases in sorted(paths.items()):
        world = trial.world(seed, history)
        _, acquired = trial.life.legacy_run(world, proposal, True)
        agent = DirectionStrengthLearner(StructuralLearner.restore(acquired))
        for tick, row in enumerate(world["main"][:640], 1):
            agent.observe(tick, row)
            if tick % 64 == 0:
                agent.review(tick, world["selection"][str(tick)])
        checkpoint = agent.checkpoint()
        key = hashlib.sha256(checkpoint.encode()).hexdigest()
        checkpoints.add(key)
        pred = DirectionStrengthLearner.restore(checkpoint).observe(641, world["main"][640])
        for _, _, stored in cases:
            assert len(pred) == len(stored) == 3 and max(abs(x-y) for x,y in zip(pred,stored)) < EPS
        before = [analyse(agent, ch, choice) for ch, choice, _ in cases]
        end = 640 + GAP
        for tick in range(641, end):
            agent.observe(tick, None)
        for (ch, choice, _), (f, s, F, S, p0) in zip(cases, before):
            pre0, zero = response(agent, ch, choice, end, 0)
            pre1, one = response(agent, ch, choice, end, 1)
            m, M = R*f + T*s, R*F + T*S
            p, gap = 0.5 + m/(2*(2+M)), 1/(3+M)
            err = max(abs(pre0-p), abs(pre1-p), abs((one-zero)-gap),
                      abs(one-(p+(1-p)*gap)), abs(zero-p*(1-gap)))
            assert err < EPS
            # With f,s and total strength known, F ranges from |f| to F+S-|s|.
            # These sharp bounds concern admissible real states, not paths of the simulator.
            lo = R*(F+S) + (T-R)*abs(s)
            hi = T*(F+S) - (T-R)*abs(f)
            assert lo-EPS <= M <= hi+EPS
            cutoff = K*(R+T)
            ambig = lo+EPS < cutoff < hi-EPS
            assert signed(one-zero-1/(3+cutoff)) == signed(cutoff-M)
            result = dict(reversal=signed(p0-0.5)*signed(p-0.5) == -1,
                          ambiguous=ambig, more_responsive=signed(cutoff-M) == 1,
                          tie=signed(cutoff-M) == 0, gap=gap, error=err,
                          lower_mass=lo, upper_mass=hi,
                          ambiguous_range=1/(3+lo)-1/(3+hi))
            target = (key, ch, tuple(choice["selected"]["members"]))
            assert distinct.setdefault(target, result) == result
    rows = list(distinct.values())
    assert len(rows) == 192 and len(checkpoints) == 96
    def count_at(k):
        return sum(x["lower_mass"]+EPS < k*(R+T) < x["upper_mass"]-EPS for x in rows)
    # The response comparison is a design choice. Show sensitivity to that choice.
    sensitivity = {k: count_at(k) for k in (5, 10, 15, 20, 25, 30, 35, 40)}
    assert sensitivity[K] == sum(x["ambiguous"] for x in rows)
    return dict(advaita_archive_sha256=HASH, paths=len(paths), checkpoints=len(checkpoints),
                distinct_targets=len(rows), gap_ticks=GAP, reference_strength_per_bank=K,
                strict_direction_reversals=sum(x['reversal'] for x in rows),
                response_above_reference=sum(x['more_responsive'] for x in rows),
                response_ties=sum(x['tie'] for x in rows),
                ambiguous_given_margins_and_total=sum(x['ambiguous'] for x in rows),
                ambiguous_without_direction_reversal=sum(x['ambiguous'] and not x['reversal'] for x in rows),
                ambiguous_by_reference_mass_per_bank=sensitivity,
                median_width_possible_response=median(x['ambiguous_range'] for x in rows),
                median_response=median(x['gap'] for x in rows),
                max_absolute_error=max(x['error'] for x in rows))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Run python3 -B response_check.py /path/to/advaita-agent")
    print(json.dumps(check(Path(sys.argv[1]).expanduser().resolve()), indent=2))
