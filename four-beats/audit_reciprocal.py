"""Audit live forecasts, follow each frozen duet to repetition, and swap partners."""
import argparse
import csv
from collections import Counter
from itertools import product
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import reciprocal as game


CSV = Path(__file__).with_name('reciprocal-runs.csv')
STATES = list(product(range(4), repeat=2))


def pairs(encoded):
    return [divmod(int(digit, 16), 4) for digit in encoded]


def rules(row):
    return tuple(tuple(map(int, row[name])) for name in
                 ('alice_predict', 'alice_play', 'bob_predict', 'bob_play'))


def play(tables, state):
    ap, ar, bp, br = tables
    a, b = state
    # Predictions ordered by the *singer* of the note being predicted.
    return (ar[b], br[a]), (bp[b], ap[a])


def continuation(tables, state):
    """Return the transient and exactly one cycle, including all predictions."""
    seen, played, correct = {}, [], []
    while state not in seen:
        seen[state] = len(played)
        played.append(state)
        state, guesses = play(tables, state)
        correct.append(state == guesses)
    start = seen[state]
    return played[:start], played[start:], correct


def measure(row):
    notes = pairs(row['played'])
    guesses = pairs(row['predicted'])
    assert len(notes) == game.BEATS+1 and len(guesses) == game.BEATS
    duet = rules(row)
    assert all(len(r) == 4 and set(r) <= set(range(4)) for r in duet)
    ap, ar, bp, br = duet
    if row['method'] != 'separate':
        assert ap == ar and bp == br
    if row['method'] == 'fixed':
        for now, after, forecast in zip(notes, notes[1:], guesses):
            played, predicted = play(duet, now)
            assert forecast == predicted
            if row['explore'] == '0':
                assert after == played
    hits = np.equal(notes[1:], guesses)
    both = hits.all(axis=1)
    before, cycle, correct = continuation(duet, notes[-1])
    moving = len(cycle) >= 3 and all(len(set(part)) >= 2 for part in zip(*cycle))
    depends = len(set(ar)) > 1 and len(set(br)) > 1
    panel = [actual == forecast for actual, forecast in (play(duet, s) for s in STATES)]
    assert sum(panel) == sum(ap[x] == br[x] for x in range(4))*sum(bp[x] == ar[x] for x in range(4))
    a, b = notes[-1]
    changed = [panel[4*x+y] for x, y in STATES if (a == x) != (b == y)]
    assert len(changed) == 6
    return dict(first=both[:32].mean(), last=both[-32:].mean(),
                alice=hits[-32:, 1].mean(), bob=hits[-32:, 0].mean(),
                period=len(cycle), transient=len(before), exact=all(correct),
                moving=moving, success=all(correct) and moving,
                distinct=all(correct) and moving and any(x != y for x, y in cycle),
                panel=np.mean(panel), changed=np.mean(changed), full=all(panel),
                responsive=all(panel) and depends, strong=all(panel) and moving)


def load(path=CSV):
    groups = {arm: [] for arm in game.ARMS}
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            assert row['explore'] in ('0', '1')
            arm = bool(int(row['explore'])), row['method']
            assert int(row['seed']) == game.SEEDS[len(groups[arm])]
            groups[arm].append(row)
    for arm, rows in groups.items():
        assert len(rows) == len(game.SEEDS)
        for first, row in zip(groups[game.ARMS[0]], rows):
            assert first['played'][0] == row['played'][0]
            assert first['predicted'][0] == row['predicted'][0]
    return groups


def evaluate(rows):
    metrics = [measure(row) for row in rows]
    return {k: np.array([m[k] for m in metrics]) for k in metrics[0]}


def swapped(rows):
    """All off-diagonal pairs, exact over all 16 contexts, no retraining."""
    ap, ar, bp, br = np.array([rules(r) for r in rows]).transpose(1, 0, 2)
    a_correct = (ap[:, None, :] == br[None, :, :]).mean(axis=2)
    b_correct = (ar[:, None, :] == bp[None, :, :]).mean(axis=2)
    return (a_correct*b_correct)[~np.eye(len(rows), dtype=bool)].mean()


def active_changes(row, opening):
    """How many players changed their answer on a note in the final cycle?"""
    t, old = rules(row), rules(opening)
    _, cycle, _ = continuation(t, pairs(row['played'])[-1])
    return int(any(t[1][b] != old[1][b] for a, b in cycle)) + int(
        any(t[3][a] != old[3][a] for a, b in cycle))


def only_one(seed):
    return [game.record(seed, False, 'inertial', fixed_side=side) for side in (1, 0)]


def unilateral(groups, workers):
    """Exploratory follow-up from the same openings with one rule held fixed."""
    rows = groups[False, 'inertial']
    baseline = groups[False, 'fixed']
    passed = evaluate(rows)['success']
    with Pool(workers) as pool:
        results = list(pool.imap(only_one, game.SEEDS))
    either = np.zeros_like(passed)
    for side, arm in enumerate(zip(*results)):
        for row, original in zip(arm, baseline):
            assert row['played'][0] == original['played'][0]
            assert row['predicted'][0] == original['predicted'][0]
            frozen = 2*(1-side)
            assert rules(row)[frozen:frozen+2] == rules(original)[frozen:frozen+2]
        m = evaluate(arm)
        either |= m['success']
        print(('Alice', 'Bob')[side], 'alone learns: exact, moving passes, full:',
              m['exact'].sum(), m['success'].sum(), m['full'].sum())
    print('Moving passes in joint practice that failed both one-learner branches:',
          sum(passed & ~either))
    print('No moving pass with either one learner or neither:',
          sum(passed & ~either & ~evaluate(baseline)['success']))


def report(groups):
    data = {arm: evaluate(rows) for arm, rows in groups.items()}
    ids = np.random.default_rng(604).integers(len(game.SEEDS), size=(10000, len(game.SEEDS)))
    for explore in (False, True):
        print('Practice with probes' if explore else 'Leaders only')
        print('method     first%  last%  Alice%   Bob% | exact  p1  p2 moves pass distinct | '
              'changed% panel% swap% full responsive full+moving')
        for method in game.METHODS:
            x = data[explore, method]
            live = [100*x[k].mean() for k in ('first', 'last', 'alice', 'bob')]
            counts = [x['exact'].sum(), sum(x['period'] == 1), sum(x['period'] == 2),
                      x['moving'].sum(), x['success'].sum(), x['distinct'].sum()]
            probes = [x['changed'].mean(), x['panel'].mean(), swapped(groups[explore, method])]
            print(f'{method:9}', *(f'{v:6.2f}' for v in live), '|',
                  *(f'{v:3d}' for v in counts), '|', *(f'{100*v:6.2f}' for v in probes),
                  *(f'{x[k].sum():4d}' for k in ('full', 'responsive', 'strong')))
        x = data[explore, 'inertial']
        changes = Counter(active_changes(row, initial) for row, initial, ok in
                          zip(groups[explore, 'inertial'], groups[False, 'fixed'], x['success']) if ok)
        print('Players with changed replies on the final cycle:', changes)
        print('Both sang all four inputs:', sum(
            all(len(set(notes)) == 4 for notes in zip(*pairs(row['played'])[:-1]))
            for row in groups[explore, 'inertial']))
        print('Inertial: periods', Counter(map(int, x['period'])))
        print('First moving pass:', groups[explore, 'inertial'][np.flatnonzero(x['success'])[0]]['seed']
              if x['success'].any() else 'none')
        for method in ('plain', 'fixed', 'random', 'count', 'separate'):
            delta = 100*(x['success'].astype(float)-data[explore, method]['success'])
            low, high = np.quantile(delta[ids].mean(axis=1), [.025, .975])
            print(f'Moving pass, inertial minus {method} (pp): '
                  f'{delta.mean():+.3f} [{low:+.3f}, {high:+.3f}]')


def replay(groups, workers):
    with Pool(workers) as pool:
        for i, fresh in enumerate(pool.imap(game.run_seed, game.SEEDS)):
            for arm, record in zip(game.ARMS, fresh):
                if groups[arm][i] != {k: str(v) for k, v in record.items()}:
                    raise ValueError(f'Replay mismatch {arm}, seed {game.SEEDS[i]}')
    print('Verified', len(game.SEEDS)*len(game.ARMS), 'complete duets')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--retrain', action='store_true')
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--one-sided', action='store_true', help='freeze one player at a time')
    args = parser.parse_args()
    groups = load()
    report(groups)
    if args.one_sided:
        unilateral(groups, args.workers)
    if args.retrain:
        replay(groups, args.workers)
