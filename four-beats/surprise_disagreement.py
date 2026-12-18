"""Post hoc. Did disagreement identify surprising answers to possible questions?"""
import argparse
from functools import partial
from multiprocessing import Pool

import numpy as np

import audit_disagreement as audit
import disagreement as game
import evaluate_disagreement as test
import fork_disagreement as fork
from disagreement import FITS, T, W
from evaluate_disagreement import SEEDS


def leaders(seed, weights):
    """Recover the four predictions just before the choice, before either new note."""
    p = game.practice(seed, weights)
    n = len(FITS)
    pop = game.Tables(seed, n)
    other = (pop.row+n) % (2*n)
    history = np.empty((2*n, T, 4), int)
    for t in range(T):
        history[:, t] = pop.tables[:, 0]
        expired = None if t < W else (p.notes[:, t-W], p.notes[other, t-W+1])
        pop.advance(p.notes[:, t], p.notes[other, t+1], expired)
    np.testing.assert_array_equal(pop.tables[:, 0], p.tables)
    row, t = np.nonzero(p.changes[:, :-1])
    return (np.array(FITS)[row % n], row//n, t+1, history[row, t], p.votes[row, t])


def analyse(workers):
    with fork.CSV.open() as f:
        fields = f.readline().strip().split(',')
        inputs = np.loadtxt(f, dtype=int, delimiter=',')
    d = dict(zip(fields, inputs.T))
    questions = np.stack([d[k] for k in ('chosen','alt1','alt2')], axis=1)
    answers = np.stack([d[k] for k in ('answer','answer1','answer2')], axis=1)
    disputes = np.stack([d[k] for k in ('d_chosen','d_alt1','d_alt2')], axis=1)
    weights = test.policies()[:, ::len(game.CONDITIONS)]
    forecasts = []
    with Pool(workers) as pool:
        runs = pool.imap(partial(leaders, weights=weights), SEEDS)
        for seed, (fits, sides, beats, tables, votes) in zip(SEEDS, runs):
            ix = np.searchsorted(d['seed'], [seed, seed+1])
            event = slice(*ix)
            for name, expected in zip(('fit','side','beat'), (fits, sides, beats)):
                np.testing.assert_array_equal(d[name][event], expected)
            local = questions[event]
            np.testing.assert_array_equal(disputes[event], np.take_along_axis(votes, local, axis=1))
            forecasts.append(np.take_along_axis(tables, local, axis=1))
    wrong = (np.concatenate(forecasts) != answers).astype(float)
    most = disputes == disputes.max(axis=1, keepdims=True)
    least = disputes == disputes.min(axis=1, keepdims=True)
    def masked_mean(mask):
        return (wrong*mask).sum(axis=1)/mask.sum(axis=1)
    high, low, avg = masked_mean(most), masked_mean(least), wrong.mean(axis=1)
    groups = np.searchsorted(FITS, d['fit']), d['seed']-SEEDS.start
    def aggregate(values):
        result = np.zeros((len(FITS), len(SEEDS)))
        np.add.at(result, groups, values)
        return result
    boot = audit.Paired()
    print('Pre-choice leader error %, highest, uniform, lowest, selected',
          *(round(float(100*v.mean()), 3) for v in (high, avg, low, wrong[:, 0])))
    for name, delta in [('most minus uniform', high-avg), ('highest minus lowest', high-low),
                        ('selected minus uniform', wrong[:, 0]-avg)]:
        print(name, 'pp', boot.interval(100*aggregate(delta), aggregate(1)))
    return np.array([v.mean() for v in (high, avg, low, wrong[:, 0])])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    analyse(parser.parse_args().workers)
