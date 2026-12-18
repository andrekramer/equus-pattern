"""Replay saved duets with the original scalar listener and independent timing decisions."""
import argparse
import csv
from multiprocessing import Pool

import numpy as np

import reciprocal as game
import evaluate_explore as test
import repeat_explore as repeat


def masks(row):
    return np.stack([np.unpackbits(np.frombuffer(bytes.fromhex(row[name]), dtype=np.uint8))
                     for name in ('a_mask', 'b_mask')]).astype(bool)


def replay(seed, policies=None, schedule=None):
    sides = [game.Listener(seed, side, 'inertial', False) for side in (0, 1)]
    current = [s.opening for s in sides]
    played = [current]
    guesses, requested, altered = [], [], []
    for t in range(game.BEATS):
        forecasts, probes, actual, changed = [], [], [], []
        for i, player in enumerate(sides):
            own, heard = current[i], current[1-i]
            predict, regular = player.decide(own, heard, t)
            if policies is not None:
                past = [x for x, _ in player.history]
                features = [1., 1-len(set(past))/4., past.count(regular)/game.WINDOW,
                            bool(t and guesses[-1][i] != heard), own == regular,
                            sum(x[i] for x in requested[-game.WINDOW:])/game.WINDOW]
                ask = sum(w*f for w, f in zip(policies[i], features)) > 0
            else:
                ask = schedule[i, t]
            note = player.tables[-1, heard] if ask else regular
            forecasts.append(predict)
            actual.append(note)
            probes.append(ask)
            changed.append(note != regular)
        for i in range(2):
            sides[i].observe(current[i], actual[1-i])
        played.append(actual)
        guesses.append(forecasts)
        requested.append(probes)
        altered.append(changed)
        current = actual
    return tuple(np.array(v).T for v in (played, guesses, requested, altered)) + (
        np.stack([s.leader()[0] for s in sides]),)


def check(job):
    row, weights = job
    seed = int(row['seed'])
    timing = masks(row)
    notes, guesses, ask, changed, leaders = replay(seed, weights, timing)
    assert np.array_equal(timing, ask)
    assert test.digest(notes, guesses) == row['trace']
    assert tuple(map(int, row['end'])) == tuple(notes[:, -1])
    for i, side in enumerate(('alice', 'bob')):
        assert tuple(map(int, row[side])) == tuple(leaders[i])
        assert int(row[side[0]+'_changed']) == changed[i].sum()
    hits = np.all(guesses == notes[::-1, 1:], axis=0)
    assert int(row['correct']) == hits.sum()
    assert int(row['last']) == hits[-32:].sum()
    assert bool(int(row['covered'])) == all(len(set(seq[:-1])) == 4 for seq in notes)


def jobs(follow):
    if follow:
        rules = {('equal', f['seed']): f['weights'] for f in repeat.load()}
    else:
        rules = test.policies()
    with (repeat.CSV if follow else test.CSV).open(newline='') as f:
        for row in csv.DictReader(f):
            yield row, rules.get((row['method'], int(row['fit'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--repeat', action='store_true')
    args = parser.parse_args()
    with Pool(args.workers) as pool:
        for n, _ in enumerate(pool.imap(check, jobs(args.repeat), chunksize=8), 1):
            if n % 4096 == 0:
                print('Replayed', n, flush=True)
    print('Verified', n, 'duets with the original listeners')
