"""Replay the CHSH leaders as bit tables. No search or matrix operations needed."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
from itertools import product
from pathlib import Path
from statistics import mean

import chsh as game


@lru_cache(maxsize=None)
def counts(plan, field):
    """Wins in the four cells 00,01,10,11, each out of 8 fair coin triples."""
    if len(plan) != 12 or set(plan) - {'0', '1'}:
        raise ValueError(plan)
    a, write, b = plan[:4], plan[4:8], plan[8:]
    cells = []
    for x, y in product(range(2), repeat=2):
        won = 0
        for r, s, z in product(range(2), repeat=3):
            # Scalar replay: reconstruct each player's local observations.
            signal = {
                'private': s, 'prepared': r, 'decoy': int(write[2*z+r]),
                'live': int(write[2*x+r]), 'flipped': 1-int(write[2*x+r]),
            }[field]
            same = a[2*x+r] == b[2*y+signal]
            won += same != (x == y == 1)
        cells.append(won)
    return tuple(cells)


def score(plan, field):
    return sum(counts(plan, field)) / 32


def plan_space():
    """All possible readouts, independent of what the search found."""
    for field in game.FIELDS:
        hist = Counter(score(''.join(bits), field) for bits in product('01', repeat=12))
        target = 1.0 if field == 'live' else .75
        assert max(hist) == target
        print(field, 'optimal policies out of 4096:', hist[target])


def audit(rows):
    groups = {(f, m): [] for f, m in product(game.FIELDS, game.METHODS)}
    starts = {}
    for r in rows:
        seed, field = int(r['seed']), r['field']
        groups[field, r['method']].append(r)
        start = (r['initial_wins'], r['initial_best'], r['plan1'])
        assert starts.setdefault((seed, field), start) == start
        target = 32 if field == 'live' else 24
        assert sum(counts(r['plan1'], field)) <= int(r['initial_best']) <= target
        first = int(r['first_hit'])
        assert 0 <= first <= game.ex.GENERATIONS
        for g in game.CHECKPOINTS:
            total = sum(counts(r[f'plan{g}'], field))
            assert total <= target
            if total == target:
                assert 1 <= first <= g
            if first == g:
                assert total == target
    seeds = sorted({int(row['seed']) for row in rows})
    print('Search: mean win percentages; final column counts leaders at the ceiling.')
    print('field      method      pool     g1     g8    g24    g48    g96   at96')
    for (field, method), group in groups.items():
        group.sort(key=lambda r: int(r['seed']))
        assert [int(r['seed']) for r in group] == seeds
        opening = mean(int(r['initial_wins']) for r in group) / (32 * game.ex.SIZE)
        curve = []
        for g in game.CHECKPOINTS:
            rates = [score(r[f'plan{g}'], field) for r in group]
            curve.append(mean(rates))
        ceiling = 1 if field == 'live' else .75
        print(f'{field:10} {method:9}', *(f'{100*x:6.2f}' for x in [opening]+curve),
              f'{rates.count(ceiling):4}/{len(group)}')
        if method == 'inertial':
            cold = [r for r in group if int(r['initial_best']) < 32*ceiling]
            print('  no optimal opening plan:', len(cold), 'of those, finished at ceiling:',
                  sum(score(r['plan96'], field) == ceiling for r in cold))
            print('  opening pools at ceiling:', sum(int(r['initial_best']) == 32*ceiling
                  for r in group), 'ever led at ceiling:', sum(int(r['first_hit']) > 0
                  for r in group))
    print('Frozen live leaders, changing only the field:')
    for m in game.METHODS:
        pairs = groups['live', m]
        print(m, 'perfect by checkpoint:',
              [sum(score(r[f'plan{g}'], 'live') == 1 for r in pairs)
               for g in game.CHECKPOINTS])
        plans = [r['plan96'] for r in pairs]
        print('  original score distribution:', sorted(Counter(score(p, 'live') for p in plans).items()))
        for f in ('live', 'decoy', 'prepared', 'flipped'):
            print(f'  {f}: {100*mean(score(p, f) for p in plans):.2f}%')
        winners = [p for p in plans if score(p, 'live') == 1]
        if winners:
            print('  perfect signals (0011 copies x, 1100 reverses x):',
                  sorted(Counter(p[4:8] for p in winners).items()))
            print('  example:', next((r['seed'], r['plan96']) for r in pairs
                                    if score(r['plan96'], 'live') == 1))
    return groups


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, nargs='?',
                        default=Path(__file__).with_name('chsh-runs.csv'))
    parser.add_argument('--retrain', action='store_true', help='also check every search from its seed')
    args = parser.parse_args()
    with args.file.open(newline='') as src:
        rows = list(csv.DictReader(src))
    plan_space()
    audit(rows)
    if args.retrain:
        sources = Counter()
        for r in rows:
            replay = game.evaluate(int(r['seed']), r['field'], r['method'], first_sources=sources)
            if {k: str(v) for k, v in replay.items()} != r:
                raise ValueError(f'Search mismatch: {r}')
        for method in game.METHODS:
            print(method, 'first perfect live leader:',
                  {k: sources['live', method, k] for k in
                   ('initial', 'offspring', 'fresh', 'retained', 'none')})
        print(f'Reproduced all {len(rows)} runs.')
