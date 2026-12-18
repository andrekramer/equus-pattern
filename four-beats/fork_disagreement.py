"""Change one question, release both players, then test use of that one answer."""
from pathlib import Path

import numpy as np

import disagreement as game
from disagreement import FITS, CONDITIONS, T, LENGTH, SLIP, practice, perform
from evaluate_curiosity import reconstruct
from evaluate_disagreement import policies, run


CSV = Path(__file__).with_name('disagreement-forks.csv')


def scores(p, correct):
    return p.hits.sum(axis=1)+correct.sum(axis=1)


def withheld(seed, notes, performance, row, t):
    """Each column of the batch is one fork. Mask only its questioner's answer."""
    n = len(row)
    assert len(notes) == 2*n
    hide = np.zeros((2*n, T), bool)
    hide[row, t+1] = True
    tables = reconstruct(seed, notes, hide)
    guesses = np.take_along_axis(tables[row], performance[row, :-1], axis=1)
    return (guesses == performance[(row+n) % (2*n), 1:]).sum(axis=1)


def branch(seed, weights, p, music, correct, rows, times):
    """For each event, stack the two other departures, then the usual reply."""
    n, k = weights.shape[1], len(rows)
    idx = np.arange(k)
    side, pair = np.divmod(rows, n)
    usual, chosen = p.usual[rows, times], p.notes[rows, times+1]
    assert (usual != chosen).all() and (times < T-1).all()
    other = np.arange(4)
    available = (other != usual[:, None]) & (other != chosen[:, None])
    alt1, alt2 = np.where(available)[1].reshape(k, 2).T
    new = np.stack((alt1, alt2, usual))
    times3, cols = np.tile(times, 3), np.tile(pair, 3)
    focus = np.tile(side, 3)*3*k+np.arange(3*k)
    partner = (focus+3*k) % (6*k)
    force = np.full((6*k, T), -1, np.int8)
    force[focus, times3] = new.ravel()
    q = practice(seed, weights[:, cols], force=force)
    # Both histories must agree up to the fork, including the partner's
    # simultaneous note. Both can react on the next beat.
    source = np.tile(rows, 3)
    before = np.arange(T+1) <= times3[:, None]
    assert (q.notes[focus][before] == p.notes[source][before]).all()
    assert (q.notes[partner][before] == p.notes[(source+n) % (2*n)][before]).all()
    assert (q.notes[partner, times3+1] == p.notes[(source+n) % (2*n), times3+1]).all()
    assert (q.notes[focus, times3+1] == new.ravel()).all()
    replay, outcome = perform(seed, q, SLIP, LENGTH)
    totals = scores(q, outcome)[focus].reshape(3, k)

    # Align the three questions in order: actual, alternative one, alternative two.
    # The first two branch groups share the same paired exogenous draws.
    def stack(actual, forks):
        return np.concatenate([np.concatenate([actual[pair+i*n],
                               forks[i*3*k:i*3*k+2*k]]) for i in (0, 1)])
    hidden = withheld(seed, stack(p.notes, q.notes), stack(music, replay), focus, times3)
    observed = np.vstack([correct[rows].sum(axis=1), outcome[focus[:2*k]].sum(1).reshape(2, k)])
    lost = observed-hidden.reshape(3, k)
    replies = np.vstack([p.notes[(rows+n) % (2*n), times+2],
                         q.notes[partner, times3+2].reshape(3, k)])
    return dict(seed=np.full(k, seed), fit=np.array(FITS)[pair], side=side, beat=times+1,
                after_hit=(p.hits[rows, times-1] & (times > 0)).astype(int),
                usual=usual, chosen=chosen, alt1=alt1, alt2=alt2,
                d_usual=p.votes[rows, times, usual], d_chosen=p.votes[rows, times, chosen],
                d_alt1=p.votes[rows, times, alt1], d_alt2=p.votes[rows, times, alt2],
                answer=replies[0], answer1=replies[1], answer2=replies[2], stay_answer=replies[3],
                score=scores(p, correct)[rows], score1=totals[0], score2=totals[1], stay=totals[2],
                lost=lost[0], lost1=lost[1], lost2=lost[2])


def evaluate(seed, weights):
    p = practice(seed, weights)
    music, correct = perform(seed, p, SLIP, LENGTH)
    rows, times = np.nonzero(p.changes[:, :-1])
    records = []
    for start in range(0, len(rows), 128):
        subset = slice(start, start+128)
        data = branch(seed, weights, p, music, correct, rows[subset], times[subset])
        records.extend(dict(zip(data, values)) for values in zip(*data.values()))
    return records


if __name__ == '__main__':
    run(__doc__, evaluate, CSV, policies()[:, ::len(CONDITIONS)])
