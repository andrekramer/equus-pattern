"""Repeat the four-rotor comparisons on unused seeds. Store paired beat counts."""
import argparse
import csv
from pathlib import Path

import numpy as np

import audit_switch
import switch as sw

SEEDS = range(3000, 3256)


def run(seeds):
    for seed in seeds:
        for schedule in ('mixed', 'archive'):
            for method in ('inertial', 'plain'):
                result = dict(seed=seed, schedule=schedule, method=method)
                for history, prefix in [('ABA', 'return'), ('BBA', 'first')]:
                    args = seed, '4', schedule, method, history
                    _, b, a = sw.evaluate(*args, sw.train(*args))
                    if history == 'ABA':
                        result.update(change24=b['first24'], change96=b['g96'])
                    for key in ('before', 'g1', 'first24', 'g96'):
                        result[f'{prefix}_{key}'] = a[key]
                yield result


def report(rows):
    assert len(rows) == 4*len(SEEDS)
    for schedule in ('mixed', 'archive'):
        def group(method):
            arm = sorted((r for r in rows if r['schedule'] == schedule and r['method'] == method),
                         key=lambda r: int(r['seed']))
            assert [int(r['seed']) for r in arm] == list(SEEDS)
            return {key: 100*np.array([int(r[key]) for r in arm]) /
                    (sw.BEAT_COUNT * (sw.EARLY if key.endswith('24') else 1))
                    for key in list(arm[0])[3:]}

        inertial, plain = group('inertial'), group('plain')
        print(schedule, 'inertial %, plain %, paired difference in points [95% interval]')
        for key in inertial:
            a, b = inertial[key], plain[key]
            print(key, f'{a.mean():.2f} {b.mean():.2f}', audit_switch.interval(a-b))
        savings = []
        for arm in (inertial, plain):
            benefit = arm['return_first24'] - arm['first_first24']
            savings.append(benefit)
            print('Return minus first A after BB', audit_switch.interval(benefit))
        print('Momentum effect on savings', audit_switch.interval(savings[0]-savings[1]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='rerun and create a new CSV')
    args = parser.parse_args()
    if args.output:
        if args.output.exists():
            parser.error(f'{args.output} already exists')
        records = list(run(SEEDS))
        sw.write(args.output, records)
    else:
        with Path(__file__).with_name('switch-repeat.csv').open() as source:
            records = list(csv.DictReader(source))
    report(records)
