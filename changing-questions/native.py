"""One unlabelled continuation of each saved Advaita acquisition, with no edits."""
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

CASES_SHA = "42a593574c84051cf51a5a9567dc20697a8dcf98b770bc440924c2f8f896a883"
GAP = 64
EPS = 1e-10


def sign(x):
    return int(x > EPS) - int(x < -EPS)


def margin(bank):
    return (2 * (bank["direction"] or 0) - 1) * bank["strength"]


def read_pair(total, contrast, fast, slow):
    return ((fast + slow) * total + (fast - slow) * contrast) / 2


def controls():
    # 18/20 versus 2/20 in each bank, then exchange the banks.
    fast, slow = 2**(-GAP/64), 2**(-GAP/1024)
    delayed = [read_pair(0, c, fast, slow) for c in (32, -32)]
    assert [sign(x) for x in delayed] == [-1, 1]
    assert all(read_pair(0, c, fast, fast) == 0 for c in (32, -32))
    return delayed


def run(root):
    archive = root / "results/cell-duration-confirmation-v1/cases.jsonl.gz"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != CASES_SHA:
        raise ValueError("Unexpected cell-duration archive")
    sys.path[:0] = [str(root), str(root / "experiments")]
    import direction_strength_trial as trial
    from advaita.direction_strength import DirectionStrengthLearner
    from advaita.structural import StructuralLearner

    paths = defaultdict(list)
    with gzip.open(archive, "rt") as records:
        for case in map(json.loads, records):
            key = (case["seed"], case["history"], case["proposal"])
            paths[key].append((case["target"], case["decision"],
                               case["branches"]["none"]["predictions"][0]))
    assert len(paths) == 120
    results = defaultdict(Counter)
    unique = set()
    distinct_targets = {}
    first = None
    maximum = 0.
    for (seed, history, proposal), targets in sorted(paths.items()):
        world = trial.world(seed, history)
        assert sorted(t for t, _, _ in targets) == [world["affected"], 2]
        _, encoded = trial.life.legacy_run(world, proposal, True)
        agent = DirectionStrengthLearner(StructuralLearner.restore(encoded))
        for t, row in enumerate(world["main"][:640], 1):
            agent.observe(t, row)
            if t % 64 == 0:
                agent.review(t, world["selection"][str(t)])
        data = agent.checkpoint()
        checkpoint = hashlib.sha256(data.encode("utf-8")).hexdigest()
        unique.add(checkpoint)
        twin = DirectionStrengthLearner.restore(data)
        predicted = twin.observe(641, world["main"][640])
        for _, _, saved in targets:
            assert len(predicted) == len(saved) == 3
            assert max(abs(x-y) for x, y in zip(predicted, saved)) < EPS

        def inspect():
            return [agent.inspect_cell(t, dec["x"], dec["a"]) for t, dec, _ in targets]

        before = inspect()
        for t in range(641, 641+GAP):
            agent.observe(t, None)
        for (target, dec, _), info, later in zip(targets, before, inspect()):
            assert info["binding"] == later["binding"] == dec["selected"]
            assert info["command"] is None and later["command"] is None
            assert (info["fast_half_life"], info["slow_half_life"]) == (64, 1024)
            f, s = margin(info["fast"]), margin(info["slow"])
            total, contrast = f+s, f-s
            score = read_pair(total, contrast, 2**(-GAP/64), 2**(-GAP/1024))
            # For an equal-pole prior, (2p - 1) times the denominator is the margin.
            def observed(cell):
                size = 2 + cell["fast"]["strength"] + cell["slow"]["strength"]
                return (2*cell["probability"] - 1) * size

            truth = observed(later)
            maximum = max(maximum, abs(total-observed(info)), abs(score-truth))
            assert maximum < EPS and sign(score) == sign(truth)
            assert sign(read_pair(total, contrast, .5, .5)) == sign(.5*total)
            flip = sign(total) * sign(truth) == -1
            tie = sign(total) * sign(truth) == 0
            key = (checkpoint, target, tuple(info["binding"]["members"]))
            assert distinct_targets.setdefault(key, flip) == flip
            for name in (history, "all"):
                results[name].update(targets=1, strict_reversals=int(flip), ties=int(tie),
                                     pair_errors=int(sign(score) != sign(truth)),
                                     opposing_banks=int(sign(f)*sign(s) == -1))
            if flip and first is None:
                first = dict(seed=seed, history=history, proposal=proposal, channel=target,
                             members=info["binding"]["members"], fast_margin=f, slow_margin=s,
                             before=info["probability"], after=later["probability"])
    assert results["all"]["targets"] == 240
    return dict(archive_sha256=CASES_SHA, paths=len(paths), gap=GAP, counts=results,
                unique_checkpoints=len(unique), distinct_targets=len(distinct_targets),
                distinct_reversals=sum(distinct_targets.values()),
                max_margin_error=maximum, first_reversal=first, constructed_margins=controls())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep all checks enabled")
    here = Path(__file__).resolve()
    path = Path(sys.argv[1]).expanduser() if len(sys.argv)>1 else here.parents[2]/"advaita-agent"
    print(json.dumps(run(path.resolve()), indent=2, sort_keys=True))
