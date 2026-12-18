"""Private inertial VSR. Can competing predictions guide a player's questions?"""
import argparse
from dataclasses import dataclass
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import curiosity as game
from curiosity import T, W, SLIP, Tables, draws, ex, perform

LENGTH = 4*T
FITS = tuple(range(150000, 166000, 1000))
CONDITIONS = ('own', 'scrambled', 'blind', 'reliable')
INPUTS = ('bias', 'usual_disagreement', 'fresh_disagreement', 'miss', 'repeat', 'changed')
RULES = Path(__file__).with_name('disagreement-rules.json')
VOTERS = ex.SIZE-2  # exclude both fresh immigrants, including the proposer
PAIRS = VOTERS*(VOTERS-1)//2


@dataclass
class Practice:
    notes: np.ndarray
    hits: np.ndarray
    tables: np.ndarray
    changes: np.ndarray
    usual: np.ndarray
    fresh: np.ndarray
    votes: np.ndarray
    exchanged: np.ndarray
    final_votes: np.ndarray


def disagreements(tables):
    """Unordered pairs with different answers, for each listener and prompt."""
    # A separate 4-bin histogram for each (listener, possible prompt).
    offsets = 4*np.arange(len(tables)*4).reshape(-1, 1, 4)
    codes = tables[:, :VOTERS] + offsets
    hist = np.bincount(codes.ravel(), minlength=16*len(tables)).reshape(-1, 4, 4)
    return (VOTERS**2 - (hist*hist).sum(axis=2))//2


def permutations(seed, n):
    """One private pitch relabelling per beat, paired across candidate rules."""
    order = [np.random.default_rng([seed, side, 41]).random((T, 4)).argsort(axis=1)
             for side in range(2)]
    return np.repeat(order, n, axis=0)


def choose(w, usual, fresh, miss, repeat, recent):
    return (w[:, 0] + w[:, 1]*(usual/PAIRS) + w[:, 2]*(fresh/PAIRS)
            + w[:, 3]*miss + w[:, 4]*repeat + w[:, 5]*(recent/W)) > 0


def practice(seed, weights, modes='own', force=None, *, redirect=None, picker=None):
    """Rows are all Alices then all Bobs. -1 leaves an action free, 0..3
    forces an absolute note, 4..6 forces a departure by 1..3 from the leader,
    and 7 requests the fresh proposal even if it matches the leader.
    Only the evaluator can force a note or exchange the two readings.
    """
    _, n, _ = weights.shape
    mode = np.tile(np.broadcast_to(modes, (n,)), 2)
    if not np.isin(mode, CONDITIONS+('exchange',)).all():
        raise ValueError(modes)
    shuffled, blind, swap = mode == 'scrambled', mode == 'blind', mode == 'exchange'
    perms = permutations(seed, n) if shuffled.any() else None
    pop = Tables(seed, n)
    row, other = pop.row, (pop.row+n) % (2*n)
    w = weights.reshape(2*n, len(INPUTS))
    notes = np.empty((2*n, T+1), int)
    notes[:, 0] = np.repeat(pop.opening, n)
    hits, changes, exchanged = np.zeros((3, 2*n, T), bool)
    usual, fresh = np.empty((2, 2*n, T), np.uint8)
    votes = np.empty((2*n, T, 4), np.uint8)
    miss, recent = np.zeros(2*n, bool), np.zeros(2*n, int)
    for t in range(T):
        own = notes[:, t]
        heard = own[other]
        guess = pop.tables[row, 0, own]
        u, f = pop.tables[row, 0, heard], pop.tables[row, -1, heard]
        usual[:, t], fresh[:, t] = u, f
        d = disagreements(pop.tables)
        votes[:, t] = d
        if perms is not None:
            d[shuffled] = np.take_along_axis(d[shuffled], perms[shuffled, t], axis=1)
        d[blind] = 0
        du, df = d[row, u], d[row, f]
        change = choose(w, du, df, miss, u == own, recent)
        backwards = choose(w, df, du, miss, u == own, recent)
        exchanged[:, t] = backwards & (f != u)
        action = np.where(np.where(swap, backwards, change), f, u)
        if redirect is not None:
            action = redirect(t, u, d, miss, u == own, recent, action)
        if picker is not None:
            # Private forecasts only. The answer is unavailable until both commit.
            action = picker(t, own, heard, pop.tables, d, miss, recent, action)
        if force is not None:
            code = force[:, t]
            action = np.where(code < 0, action, np.where(code < 4, code, (u+code-3) % 4))
            action[code == 7] = f[code == 7]
        notes[:, t+1] = action
        changes[:, t] = action != u
        # Only now can either listener see the other's new note.
        answer = action[other]
        miss = guess != answer
        hits[:, t] = ~miss
        recent += changes[:, t]
        expired = None
        if t >= W:
            recent -= changes[:, t-W]
            expired = notes[:, t-W], notes[other, t-W+1]
        pop.advance(own, answer, expired)
    return Practice(notes, hits, pop.tables[:, 0].copy(), changes, usual, fresh, votes, exchanged,
                    disagreements(pop.tables))


def points(seed, weights, condition, length):
    p = practice(seed, weights, condition)
    _, correct = perform(seed, p, 0. if condition == 'reliable' else SLIP, length)
    return (p.hits.sum(axis=1) + correct.sum(axis=1)).reshape(2, -1)


def jobs():
    return [(seed, name, LENGTH) for seed in FITS for name in CONDITIONS]


def fit(job):
    return game.fit(job, score=points)


def load(path=RULES):
    data = json.loads(path.read_text())
    assert data['length'] == LENGTH and data['inputs'] == list(INPUTS)
    assert [(r['seed'], r['condition'], LENGTH) for r in data['fits']] == jobs()
    return data['fits']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--output', type=Path, help='create new JSON, otherwise verify all fits')
    args = parser.parse_args()
    with Pool(args.workers) as pool:
        fits = []
        for item in pool.imap(fit, jobs()):
            fits.append(item)
            print(item['seed'], item['condition'], item['selection_points'], flush=True)
    if args.output:
        with args.output.open('x') as out:
            json.dump(dict(inputs=INPUTS, length=LENGTH, fits=fits), out, indent=2)
            out.write('\n')
    else:
        assert fits == load()
        print('Reproduced', len(fits), 'pairs of rules.')
