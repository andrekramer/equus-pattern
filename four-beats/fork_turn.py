"""Fork identical populations. Reverse the six velocities once, or leave them alone."""
import argparse
import csv
from pathlib import Path

import numpy as np

import turn


SEEDS = range(51000, 51256)
HORIZON = 10
CSV = Path(__file__).with_name('turn-fork.csv')


def fork(seed, shots, continued, flip):
    """The intervention changes only inherited velocities, never the four settings."""
    path = turn.path(seed, turn.MAIN[2])[:turn.LEG+HORIZON+1].copy()
    if continued:
        path[turn.LEG:] = 2*path[turn.LEG-1] - path[turn.LEG:]
    updates = 0
    parents = []

    def variation(search, signs, angles, velocity, scale, method):
        nonlocal updates
        updates += 1
        if updates == turn.WARM+turn.LEG:
            parents.append(np.column_stack((angles, velocity)))
            if flip:
                velocity[:turn.ex.KEEP] *= -1
        turn.propose(search, signs, angles, velocity, scale, method)

    history = turn.train(seed, shots, turn.MAIN[1], 'inertial', path, variation=variation)
    win = turn.diagnostics(history, path)['win']
    return parents[0], history, win


def run(seed, shots):
    # All four worlds share every candidate, velocity and draw up to the fork.
    record = dict(seed=seed, shots=shots)
    start = None
    for path, continued in [('continue', True), ('reverse', False)]:
        for variant, flip in [('keep', False), ('flip', True)]:
            state, settings, win = fork(seed, shots, continued, flip)
            first = settings[:turn.LEG+1]
            if start is None:
                start = state, first
            np.testing.assert_array_equal(state, start[0])
            np.testing.assert_array_equal(first, start[1])
            if not flip:
                before = win[turn.LEG]
            else:
                assert win[turn.LEG] == before
            # The first incumbent affected is measured on step 92.
            record[path+'_'+variant] = win[-HORIZON:].mean()
    return record


def generate(output):
    with output.open('x', newline='') as out:
        writer = None
        for shots in (turn.MAIN[0], 0):
            for seed in SEEDS:
                record = run(seed, shots)
                if writer is None:
                    writer = csv.DictWriter(out, fieldnames=record, lineterminator='\n')
                    writer.writeheader()
                writer.writerow(record)


def report(path, replay):
    with path.open(newline='') as src:
        rows = list(csv.DictReader(src))
    assert len(rows) == 2*len(SEEDS)
    ids = np.random.default_rng(512).integers(len(SEEDS), size=(10000, len(SEEDS)))
    for shots in (turn.MAIN[0], 0):
        data = [r for r in rows if int(r['shots']) == shots]
        assert [int(r['seed']) for r in data] == list(SEEDS)
        if replay:
            for row in data:
                fresh = run(int(row['seed']), shots)
                assert row == {k: str(v) for k, v in fresh.items()}
        print(shots or 'exact', 'shots, keep minus flip (percentage points)')
        for scenario in ('continue', 'reverse'):
            keep, flip = [100*np.array([float(r[scenario+'_'+k]) for r in data])
                          for k in ('keep', 'flip')]
            d = keep-flip
            interval = np.quantile(d[ids].mean(axis=1), [.025, .975])
            print(scenario, 'keep', keep.mean(), 'flip', flip.mean(), 'delta', d.mean(), interval)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='generate a new CSV instead of reading the saved file')
    parser.add_argument('--retrain', action='store_true', help='reproduce all four branches per seed')
    args = parser.parse_args()
    if args.output:
        generate(args.output)
    report(args.output or CSV, args.retrain)
