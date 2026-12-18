"""Try every departure on uniform histories and hide each answer on its own tape."""
from pathlib import Path

import numpy as np

import answer_value as value
import ask_value as ask
import disagreement as game
from answer_value import FITS, SEEDS, SLIP, LENGTH, T, TARGETS, Uniform, alternatives
from evaluate_disagreement import run
from rank_disagreement import timing, order


CSV = Path(__file__).with_name('answer-value-forks.csv')


def decisions(seed, listener, p, r, t, rules, model):
    n = rules.shape[1]
    side, pair = np.divmod(r, n)
    u = p.usual[r, t]
    x = listener.read(p, r, t)
    pred = ask.predict(x, model, side)
    v = pred[:, :, 0]
    beta = ask.strength(rules[side, pair], listener.previous[r, t],
                        p.notes[r, t] == u, listener.recent[r, t], p.votes[r, t, u], v)
    draw = value.noise(seed, n)[r, t]
    shuffled = np.take_along_axis(v, order(seed, 53, n)[r, t], axis=1)
    pick = dict(learned=(beta[:, None]*v+draw).argmax(1),
                shuffle=(beta[:, None]*shuffled+draw).argmax(1), uniform=draw.argmax(1))
    for k, name in enumerate(TARGETS):
        pick[name] = ask.best(pred[:, :, k], draw)
    pick['dispute'] = ask.best(x[:, :, 1], draw)
    assert np.array_equal(alternatives(u)[np.arange(len(r)), pick['uniform']], p.notes[r, t+1])
    return pred, beta, pick


def branches(seed, when, p, music, correct, r, t):
    """Alternatives are always in pitch order relative to the current leader."""
    n, k = when.shape[1], len(r)
    side, pair = np.divmod(r, n)
    u, chosen = p.usual[r, t], p.notes[r, t+1]
    options = alternatives(u)
    alt_ix = np.nonzero(options != chosen[:, None])[1].reshape(k, 2)
    dest = np.take_along_axis(options, alt_ix, axis=1).T.ravel()
    t2, pairs = np.tile(t, 2), np.tile(pair, 2)
    focus = np.tile(side, 2)*2*k+np.arange(2*k)
    partner = (focus+2*k) % (4*k)
    force = np.full((4*k, T), -1, np.int8)
    force[focus, t2] = dest
    q = game.practice(seed, when[:, pairs], picker=Uniform(seed, 2*k, record=False), force=force)
    # Neither side sees the substitution early. Only this player changes on beat t.
    history = np.arange(T+1) <= t2[:, None]
    source = np.tile(r, 2)
    assert (q.notes[focus][history] == p.notes[source][history]).all()
    past = np.arange(T+1) <= t2[:, None]+1
    assert (q.notes[partner][past] == p.notes[(source+n) % (2*n)][past]).all()
    assert (q.notes[focus, t2+1] == dest).all()
    replay, right = game.perform(seed, q, SLIP, LENGTH)

    # First the original, then the two other alternatives. Preserve both sides
    # of each column so masking can never mix an answer from a different path.
    def join(actual, forks):
        return np.concatenate([np.concatenate([actual[pair+i*n], forks[i*2*k:(i+1)*2*k]])
                               for i in (0, 1)])
    def align(actual, forks):
        return np.concatenate([actual[r], forks[focus]])
    after = np.r_[value.disagreement_after(p, r, t), value.disagreement_after(q, focus, t2)]
    effects = value.effects(seed, join(p.notes, q.notes), join(music, replay),
                            align(p.tables, q.tables), after, np.tile(side, 3), np.tile(t, 3))
    scores = align(p.hits.sum(1)+correct.sum(1), q.hits.sum(1)+right.sum(1))
    answers = np.r_[p.notes[(r+n) % (2*n), t+2], q.notes[partner, t2+2]]
    outcome = np.column_stack((effects, scores, answers)).reshape(3, k, -1).transpose(1, 0, 2)
    offsets = (np.r_[chosen, dest].reshape(3, k).T-u[:, None]-1) % 4
    assert (np.sort(offsets, axis=1) == np.arange(3)).all()
    return np.take_along_axis(outcome, offsets.argsort(axis=1)[:, :, None], axis=1)


def evaluate(seed, weights):
    rules, when, model = weights
    listener, p, music, correct, rows, times = value.sample(seed, when)
    pred, beta, pick = decisions(seed, listener, p, rows, times, rules, model)
    outcomes = []
    for offset in range(0, len(rows), 128):
        part = slice(offset, offset+128)
        outcomes.append(branches(seed, when, p, music, correct, rows[part], times[part]))
    outcomes = np.concatenate(outcomes)
    n = len(FITS)
    u = p.usual[rows, times]
    d = p.votes[rows[:, None], times[:, None], alternatives(u)]
    data = dict(seed=np.full(len(rows), seed), fit=np.array(FITS)[rows % n], side=rows//n,
                beat=times+1, usual=u, beta=np.round(beta, 6))
    data.update({name: a+1 for name, a in pick.items()})
    for j in range(3):
        data['d'+str(j+1)] = d[:, j]
        for i, key in enumerate(TARGETS):
            data['pred_'+key+str(j+1)] = np.round(pred[:, j, i], 6)
        for i, key in enumerate(TARGETS+('score', 'answer')):
            data[key+str(j+1)] = outcomes[:, j, i]
    return [dict(zip(data, values)) for values in zip(*data.values())]


if __name__ == '__main__':
    run(__doc__, evaluate, CSV, (ask.load(), timing(), value.load()), SEEDS)
