"""Two listeners. A correct advance forecast earns one point on every beat."""
import argparse
from dataclasses import dataclass
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import explore as old
from explore import Tables, W, ex


T = 96
SLIP = .10
FITS = tuple(range(110000, 118000, 1000))
CONDITIONS = ('reliable', 'slipping')
INPUTS = ('bias', 'usual_frequency', 'fresh_frequency', 'miss', 'repeat', 'changed')
DIM = len(INPUTS)
RULES = Path(__file__).with_name('curiosity-rules.json')


@dataclass
class Practice:
    notes: np.ndarray
    hits: np.ndarray
    tables: np.ndarray
    changes: np.ndarray
    offered: np.ndarray
    reverse_offer: np.ndarray
    switched: np.ndarray
    new: np.ndarray


def choose(w, r, f, miss, repeat, recent):
    """Frequencies, no novelty bonus or list of notes to seek."""
    return (w[:, 0] + w[:, 1]*r/W + w[:, 2]*f/W + w[:, 3]*miss
            + w[:, 4]*repeat + w[:, 5]*recent/W) > 0


def draws(seed, tag, n, length=T):
    # Use the same draws across alternatives for the same player and duet.
    values = np.stack([np.random.default_rng([seed, side, tag]).random(length) for side in (0, 1)])
    return np.repeat(values, n, axis=0)


def practice(seed, weights, *, swap=None, override=None):
    """Each batch has n simultaneous matches. Rows are all Alices then all Bobs.

    Optional controls exchange frequency readings or supply a schedule. In a
    schedule -1 means the learned choice, 0 regular, 1 fresh, 2 force a change,
    3 use an independently drawn alternative to the leader on a change beat.
    """
    _, n, _ = weights.shape
    pop = Tables(seed, n)
    row, other = pop.row, (pop.row+n) % (2*n)
    w = weights.reshape(2*n, DIM)
    reverse = np.tile(swap, 2) if swap is not None else False
    notes = np.empty((2*n, T+1), dtype=int)
    notes[:, 0] = np.repeat(pop.opening, n)
    hits, changes, offered, reverse_offer, switched, new = np.zeros((6, 2*n, T), bool)
    seen = np.zeros((2*n, 4), bool)
    miss, recent = np.zeros(2*n, bool), np.zeros(2*n, int)
    if override is not None:
        backup = 1 + (3*draws(seed, 22, n)).astype(int)
        alternate = 1 + (3*draws(seed, 35, n)).astype(int)
    for t in range(T):
        own = notes[:, t]
        heard = own[other]
        guess = pop.tables[row, 0, own]
        regular, fresh = pop.tables[row, 0, heard], pop.tables[row, -1, heard]
        if override is not None:
            # Record the offer actually used by a replay, including its backup.
            forced = override[:, t]
            fresh = np.where((forced == 2) & (regular == fresh),
                             (regular+backup[:, t]) % 4, fresh)
            fresh = np.where(forced == 3, (regular+alternate[:, t]) % 4, fresh)
        count = pop.counts.sum(axis=2)
        r, f = count[row, regular], count[row, fresh]
        offered[:, t] = (r > 0) & (f == 0)
        reverse_offer[:, t] = (r == 0) & (f > 0)
        repeat = regular == own
        ask = choose(w, r, f, miss, repeat, recent)
        switched[:, t] = choose(w, f, r, miss, repeat, recent)
        ask = np.where(reverse, switched[:, t], ask)
        if override is not None:
            ask = np.where(forced < 0, ask, forced > 0)
        # Both players commit before either sees the other player's note.
        actual = np.where(ask, fresh, regular)
        notes[:, t+1] = actual
        changes[:, t] = actual != regular
        new[:, t] = ~seen[row, actual]
        answer = actual[other]
        miss = guess != answer
        hits[:, t] = ~miss
        seen[row, own] = True
        recent += changes[:, t]
        expire = None
        if t >= W:
            expire = (notes[:, t-W], notes[other, t-W+1])
            recent -= changes[:, t-W]
        pop.advance(own, answer, expire)
    return Practice(notes, hits, pop.tables[:, 0].copy(), changes, offered,
                    reverse_offer, switched, new)


def perform(seed, p, slip, length=T):
    """Only the sounded notes enter the next beat. No learning or exploration."""
    n = len(p.tables)//2
    row = np.arange(2*n)
    other = (row+n) % (2*n)
    up = draws(seed, 20, n, length) < slip
    notes = np.empty((2*n, length+1), int)
    notes[:, 0] = p.notes[:, -1]
    correct = np.empty((2*n, length), bool)
    for t in range(length):
        current = notes[:, t]
        prediction = p.tables[row, current]
        notes[:, t+1] = (p.tables[row, current[other]] + up[:, t]) % 4
        correct[:, t] = prediction == notes[other, t+1]
    return notes, correct


def points(seed, weights, condition, length=T):
    if condition not in CONDITIONS:
        raise ValueError(condition)
    p = practice(seed, weights)
    _, hits = perform(seed, p, SLIP if condition == 'slipping' else 0., length)
    # Both phases count every forecast once, including mistakes on experimental notes.
    return (p.hits.sum(axis=1) + hits.sum(axis=1)).reshape(2, -1)


def tournament(weights, seeds, rng, condition, length, score=points):
    total = np.zeros((2, ex.SIZE), int)
    for seed in seeds:
        order = rng.permutation(ex.SIZE)
        pairs = np.stack((weights[0], weights[1, order]))
        a, b = score(seed, pairs, condition, length)
        total[0] += a
        total[1, order] += b
    return total


def fit(job, score=points):
    """Two private outer populations. Same proposal and matching scheme as explore.py."""
    seed, condition, length = job
    rng = np.random.default_rng([seed, 0])
    opponents = np.random.default_rng([seed, 1])
    shape = (2, ex.SIZE, DIM)
    w, v = rng.normal(size=shape), rng.normal(size=shape)
    sides = np.arange(2)[:, None]
    first = seed+1
    for g in range(old.ROUNDS):
        if g:
            v[:, ex.KEEP:] = (ex.BETA*v[:, old.PARENTS]
                              + old.INNOVATION*rng.normal(size=(2, len(old.PARENTS), DIM)))
            w[:, ex.KEEP:] = w[:, old.PARENTS] + .3*v[:, ex.KEEP:]
            w[:, -2:] = rng.normal(size=(2, 2, DIM))
            v[:, -2:] = rng.normal(size=(2, 2, DIM))
        scores = tournament(w, range(first, first+old.PRACTICE), opponents, condition, length, score)
        first += old.PRACTICE
        order = np.argsort(-scores, axis=1, kind='stable')
        w, v = w[sides, order], v[sides, order]
    scores = tournament(w, range(first, first+old.FINAL), opponents, condition, length, score)
    return dict(seed=seed, condition=condition, selection_points=scores.max(axis=1).tolist(),
                weights=w[np.arange(2), scores.argmax(axis=1)].tolist())


def jobs():
    return [(seed, name) for seed in FITS for name in CONDITIONS]


def load(path=RULES, length=T):
    data = json.loads(path.read_text())
    assert data.get('length', T) == length
    assert data['inputs'] == list(INPUTS)
    assert [(r['seed'], r['condition']) for r in data['fits']] == jobs()
    return data['fits']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--output', type=Path, help='create a new JSON, otherwise verify the saved fits')
    parser.add_argument('--long', action='store_true', help='fourfold performance follow-up')
    args = parser.parse_args()
    length = 4*T if args.long else T
    with Pool(args.workers) as pool:
        results = []
        for item in pool.imap(fit, [(k, c, length) for k, c in jobs()]):
            print(item['seed'], item['condition'], item['selection_points'], flush=True)
            results.append(item)
    if args.output:
        with args.output.open('x') as out:
            data = dict(inputs=INPUTS, fits=results)
            if args.long:
                data['length'] = length
            json.dump(data, out, indent=2)
            out.write('\n')
    else:
        path = RULES.with_name('curiosity-long-rules.json') if args.long else RULES
        assert results == load(path, length)
        print('All 16 fits reproduced.')
