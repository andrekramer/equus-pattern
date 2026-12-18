"""Matched tests of the four training conditions and fixed or replayed controls."""
import argparse
import csv
from functools import partial
from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import disagreement as game
from disagreement import FITS, CONDITIONS, T, W, LENGTH, SLIP, draws, practice, perform
from evaluate_curiosity import matched


SEEDS = range(170000, 170512)
CSV = Path(__file__).with_name('disagreement-runs.csv')
CONTROLS = ('exchange', 'same_times', 'same_count')


def policies():
    return np.stack([entry['weights'] for entry in game.load()], axis=1)


def keys():
    return ([(name, k) for k in FITS for name in CONDITIONS]
            + [(name, k) for name in CONTROLS for k in FITS]
            + [('never', 0), ('eighth', 0)])


def own_rows(values):
    return values.reshape(2, -1, *values.shape[1:])[:, ::len(CONDITIONS)].reshape(
        -1, *values.shape[1:])


def controls(seed, own, changes):
    n = len(FITS)
    params = np.zeros((2, 3*n+2, len(game.INPUTS)))
    params[:, :n] = own
    modes = ['exchange']*n+['own']*(2*n+2)
    force = np.full((2, 3*n+2, T), -1, dtype=np.int8)
    # Relative codes 4..6 always give a different note from the current leader.
    random_note = 4+(3*draws(seed, 46, n)).astype(int)
    for i, schedule in enumerate((changes, matched(seed, changes)), 1):
        force[:, i*n:(i+1)*n] = np.where(schedule, random_note, -1).reshape(2, n, T)
    force[:, -1] = np.where(draws(seed, 3, 1) < .125, 7, -1)
    ctrl = practice(seed, params, modes, force.reshape(-1, T))
    actual = ctrl.changes.reshape(2, -1, T)
    np.testing.assert_array_equal(actual[:, n:2*n], changes.reshape(2, n, T))
    np.testing.assert_array_equal(actual[:, 2*n:3*n].sum(2), changes.reshape(2, n, T).sum(2))
    assert not actual[:, -2].any()
    return ctrl


def diagnostics(p):
    """Only the auditor reads exposure, after all decisions are complete."""
    prior = (p.notes[:, :-1, None] == np.arange(4)).cumsum(axis=1)
    counts = np.zeros_like(prior)
    counts[:, 1:] = prior[:, :-1]
    counts[:, W+1:] -= prior[:, :-W-1]
    alternatives = p.usual[:, :, None] != np.arange(4)
    exposed = counts[alternatives].reshape(*p.changes.shape, 3)
    equal = (np.ptp(exposed, axis=2) == 0) & p.changes
    votes = p.votes.astype(int)
    chosen = np.take_along_axis(votes, p.notes[:, 1:, None], axis=2)[:, :, 0]
    # Triple the difference to keep all sums integer.
    advantage = 3*chosen-(votes*alternatives).sum(axis=2)
    previous = np.zeros_like(p.hits)
    previous[:, 1:] = p.hits[:, :-1]
    du = np.take_along_axis(votes, p.usual[:, :, None], axis=2)[:, :, 0]
    df = np.take_along_axis(votes, p.fresh[:, :, None], axis=2)[:, :, 0]
    fields = dict(offers=p.usual != p.fresh, changes=p.changes, after_hit=p.changes & previous,
                  flips=p.changes != p.exchanged, gap=advantage*p.changes,
                  equal=equal, equal_gap=advantage*equal, higher=df > du,
                  accepted=(df > du) & p.changes, reversed=(df > du) & p.exchanged)
    return {name: value.sum(axis=1) for name, value in fields.items()}


def records(seed, p, labels):
    clean, reliable = perform(seed, p, 0., LENGTH)
    noisy, slipping = perform(seed, p, SLIP, LENGTH)
    stats = diagnostics(p)
    stats.update(practice=p.hits.sum(1), clean=reliable.sum(1), slip=slipping.sum(1))
    for j, (method, fit) in enumerate(labels):
        entry = dict(seed=seed, method=method, fit=fit)
        for i, prefix in ((j, 'a_'), (j+len(labels), 'b_')):
            trace = (p.notes, p.hits, p.changes, p.usual, p.fresh, p.votes,
                     p.exchanged, clean, noisy)
            digest = sha256(b''.join(x[i].astype(np.uint8).tobytes() for x in trace))
            entry[prefix+'table'] = ''.join(map(str, p.tables[i]))
            entry.update({prefix+key: val[i] for key, val in stats.items()})
            entry[prefix+'trace'] = digest.hexdigest()[:20]
        yield entry


def evaluate(seed, weights):
    m = weights.shape[1]
    main = practice(seed, weights, list(CONDITIONS)*len(FITS))
    ctrl = controls(seed, weights[:, ::len(CONDITIONS)], own_rows(main.changes))
    return list(records(seed, main, keys()[:m])) + list(records(seed, ctrl, keys()[m:]))


def run(description, evaluate_seed, path, weights, seeds=SEEDS):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--output', type=Path, help='create a new CSV, otherwise verify saved rows')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    with Pool(args.workers) as pool:
        results = pool.imap(partial(evaluate_seed, weights=weights), seeds)
        if args.output:
            with args.output.open('x', newline='') as out:
                writer = None
                for i, rows in enumerate(results, 1):
                    if writer is None:
                        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
                        writer.writeheader()
                    writer.writerows(rows)
                    if i % 64 == 0:
                        print('Completed', i, 'starts', flush=True)
        else:
            with path.open(newline='') as src:
                reader = csv.DictReader(src)
                count = 0
                for rows in results:
                    for row in rows:
                        assert next(reader) == {k: str(v) for k, v in row.items()}
                        count += 1
                assert next(reader, None) is None
            print('Reproduced', count, 'rows in', path.name)


if __name__ == '__main__':
    run(__doc__, evaluate, CSV, policies())
