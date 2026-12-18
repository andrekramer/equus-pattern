"""Frozen tests for the missing-note experiment, including transcript interventions."""
import argparse
import csv
from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import curiosity as game
from curiosity import T, W


SEEDS = range(120000, 120512)
CSV = Path(__file__).with_name('curiosity-runs.csv')
COUNT = len(game.jobs())


LONG_SEEDS = range(130000, 130512)


def policies(length=T):
    path = game.RULES if length == T else game.RULES.with_name('curiosity-long-rules.json')
    return np.stack([np.array(r['weights']) for r in game.load(path, length)], axis=1)


def keys():
    labels = [(name+suffix, k) for suffix in ('', '_swap', '_shuffle')
              for k, name in game.jobs()]
    return labels + [('never', 0), ('eighth', 0)]


def matched(seed, changed):
    """Preserve a separate number of changed replies for each player and fit."""
    n = len(changed)//2
    return np.vstack([np.random.default_rng([seed, side, 27]).permutation(
        changed[side*n:(side+1)*n], axis=1) for side in range(2)])


def controls(seed, weights, practice):
    n = weights.shape[1]
    params = np.concatenate([weights, weights, np.zeros((2, 2, game.DIM))], axis=1)
    swapped = np.arange(2*n+2) < n
    override = np.full((2, 2*n+2, T), -1, dtype=np.int8)
    override[:, n:2*n] = 2*matched(seed, practice.changes).reshape(2, n, T)
    override[:, 2*n] = 0
    override[:, 2*n+1] = game.draws(seed, 3, 1) < .125
    ctrl = game.practice(seed, params, swap=swapped, override=override.reshape(-1, T))
    assert np.array_equal(ctrl.changes.reshape(2, -1, T)[:, n:2*n].sum(axis=2),
                          practice.changes.reshape(2, n, T).sum(axis=2))
    return ctrl


def join(first, second):
    def combined(a, b):
        return np.concatenate([a.reshape(2, -1, a.shape[-1]), b.reshape(2, -1, b.shape[-1])],
                              axis=1).reshape(-1, a.shape[-1])
    return game.Practice(*(combined(getattr(first, key), getattr(second, key))
                           for key in game.Practice.__dataclass_fields__))


def hide_masks(seed, p):
    """A note chosen at step t is answered at t+1. No answer to the last choice."""
    drop = np.zeros_like(p.changes)
    drop[:, 1:] = (p.offered & p.changes)[:, :-1]
    # Same number in each block. Random deletions may overlap the target.
    sham = np.empty_like(drop)
    n = len(drop)//2
    for side in range(2):
        rng = np.random.default_rng([seed, side, 29])
        rows = slice(side*n, (side+1)*n)
        for start in range(0, T, 16):
            block = slice(start, start+16)
            sham[rows, block] = rng.permutation(drop[rows, block], axis=1)
    return drop, sham


def reconstruct(seed, notes, mask):
    """Same notes and proposal randomness, with holes left in the 32-slot memory."""
    n = len(notes)//2
    pop = game.Tables(seed, n)
    rows = pop.row
    other = (rows+n) % (2*n)
    for t in range(T):
        own, answer = notes[:, t], notes[other, t+1]
        # Cancel the masked increment (and later its expiration) before ranking.
        pop.counts[rows, own, answer] -= mask[:, t]
        expired = None
        if t >= W:
            expired = notes[:, t-W], notes[other, t-W+1]
            pop.counts[rows, expired[0], expired[1]] += mask[:, t-W]
        pop.advance(own, answer, expired)
    return pop.tables[:, 0]


def transcript_test(seed, p, performance):
    drop, sham = hide_masks(seed, p)
    def twice(v):
        width = v.shape[-1]
        return np.repeat(v.reshape(2, 1, -1, width), 2, axis=1).reshape(-1, width)
    mask = np.stack([drop.reshape(2, -1, T), sham.reshape(2, -1, T)], axis=1)
    leaders = reconstruct(seed, twice(p.notes), mask.reshape(-1, T))
    played = twice(performance)
    hits = np.take_along_axis(leaders, played[:, :-1], axis=1) == np.roll(
        played[:, 1:], len(played)//2, axis=0)
    scores = hits.sum(axis=1).reshape(2, 2, -1)
    return drop.sum(axis=1), scores[:, 0].ravel(), scores[:, 1].ravel()


def digest(p, i, clean, noisy):
    values = [p.notes[i], p.hits[i], p.changes[i], p.offered[i], p.reverse_offer[i],
              p.switched[i], p.new[i], clean[i], noisy[i]]
    return sha256(np.hstack(values).astype(np.uint8).tobytes()).hexdigest()[:20]


def evaluate(seed):
    length = 4*T if seed in LONG_SEEDS else T
    weights = policies(length)
    main = game.practice(seed, weights)
    p = join(main, controls(seed, weights, main))
    clean, reliable = game.perform(seed, p, 0., length)
    noisy, slipping = game.perform(seed, p, game.SLIP, length)
    n = len(keys())
    indices = np.r_[0:COUNT, n:n+COUNT]
    hidden, removed, shuffled = transcript_test(seed, main, noisy[indices])
    rows = []
    for j, (name, fit) in enumerate(keys()):
        entry = dict(seed=seed, method=name, fit=fit)
        for side, prefix in enumerate(('a_', 'b_')):
            i = side*n+j
            action, offered = p.changes[i], p.offered[i]
            values = dict(table=''.join(map(str, p.tables[i])), practice=p.hits[i].sum(),
                          clean=reliable[i].sum(), slip=slipping[i].sum(),
                          changes=action.sum(), offered=offered.sum(),
                          sought=(offered & action).sum(), unseen=(offered & action & p.new[i]).sum(),
                          switched=(offered & p.switched[i]).sum(),
                          reverse=p.reverse_offer[i].sum(), away=(p.reverse_offer[i] & action).sum(),
                          trace=digest(p, i, clean, noisy))
            ix = side*COUNT+j
            for key, vals in [('hidden', hidden), ('removed', removed), ('sham', shuffled)]:
                values[key] = vals[ix] if j < COUNT else ''
            entry.update({prefix+k: v for k, v in values.items()})
        rows.append(entry)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='create a new CSV, otherwise verify all rows')
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--long', action='store_true', help='fourfold performance follow-up')
    args = parser.parse_args()
    seeds = LONG_SEEDS if args.long else SEEDS
    with Pool(args.workers) as pool:
        results = pool.imap(evaluate, seeds)
        if args.output:
            with args.output.open('x', newline='') as out:
                writer = None
                for i, rows in enumerate(results, 1):
                    if writer is None:
                        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
                        writer.writeheader()
                    writer.writerows(rows)
                    if i % 128 == 0:
                        print('Completed', i, 'starts', flush=True)
        else:
            path = CSV.with_name('curiosity-long-runs.csv') if args.long else CSV
            with path.open(newline='') as src:
                reader = csv.DictReader(src)
                for rows in results:
                    for row in rows:
                        assert next(reader) == {k: str(v) for k, v in row.items()}
                assert next(reader, None) is None
            print('Reproduced', len(seeds)*len(keys()), 'test duets')
