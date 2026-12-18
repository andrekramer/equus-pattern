"""Repeat the answer ranking on fresh histories, with and without population cues."""
import argparse
from functools import partial
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import answer_value as value
import ask_value as ask
from audit_disagreement import Paired
from fork_value import branches
from rank_disagreement import timing


TRAIN = range(250000, 251024)
TEST = range(260000, 260512)
PATH = Path(__file__).with_name('answer-value-repeat.json')
M = len(value.FEATURES)
CUTS = dict(full=list(range(M)), no_votes=[0, *range(4, 14)], votes=[0,1,2,3,14,15,16])
METHODS = [*CUTS, 'movement', 'relief', 'dispute']
COLUMNS = ['questions', 'sum_three', *METHODS, 'help', 'hurt', 'unchanged']


def fit(matrix, columns):
    ix = columns+list(range(M, M+3))
    fit = value.fit(matrix[np.ix_(ix, ix)])
    weights = np.zeros((M, 3))
    weights[columns] = fit['weights']
    return weights


def compare(seed, models):
    when = timing()
    listener, p, music, correct, r, t = value.sample(seed, when)
    n = when.shape[1]
    side, pair = np.divmod(r, n)
    x = listener.read(p, r, t)
    estimates = {k: ask.predict(x, w, side) for k, w in models.items()}
    scores = [a[:, :, 0] for a in estimates.values()]
    scores += [estimates['full'][:, :, 1], estimates['full'][:, :, 2], x[:, :, 1]]
    draw = value.noise(seed, n)[r, t]
    outcomes = []
    for start in range(0, len(r), 128):
        part = slice(start, start+128)
        outcomes.append(branches(seed, when, p, music, correct, r[part], t[part])[:, :, 0])
    y = np.concatenate(outcomes)
    picked = [y[np.arange(len(r)), ask.best(a, draw)] for a in scores]
    full = picked[0]
    data = np.column_stack([np.ones(len(r), int), y.sum(axis=1), *picked,
                            full > 0, full < 0, full == 0])
    out = np.zeros((n, len(COLUMNS)), int)
    np.add.at(out, pair, data)
    return out


def report(data):
    boot = Paired(value.FITS, TEST)
    x = dict(zip(COLUMNS, np.array(data['sums']).T))
    counts = x['questions']
    assert (counts == x['help']+x['hurt']+x['unchanged']).all()
    base = x['sum_three']/3
    print('Repeat questions, uniform expectation', counts.sum(), base.sum()/counts.sum())
    for name in METHODS:
        print(name, round(x[name].sum()/counts.sum(), 4), 'vs uniform',
              boot.interval(x[name]-base, counts), 'full minus this',
              boot.interval(x['full']-x[name], counts))
    print('Positive, negative and unchanged % for full',
          [round(100*x[k].sum()/counts.sum(), 3) for k in ('help','hurt','unchanged')])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--output', type=Path, help='create new JSON, otherwise verify')
    parser.add_argument('--report', action='store_true', help='summarise saved panel only')
    args = parser.parse_args()
    if args.report:
        report(json.loads(PATH.read_text()))
    else:
        with Pool(args.workers) as pool:
            matrices = sum(pool.imap(value.moments, TRAIN))
            models = {k: np.stack([fit(a, cols) for a in matrices]) for k, cols in CUTS.items()}
            print('Training questions', matrices[:, 0, 0], flush=True)
            sums = list(pool.imap(partial(compare, models=models), TEST))
        data = dict(columns=COLUMNS, fits=list(value.FITS), starts=[TEST.start, TEST.stop],
                    models={k: v.tolist() for k, v in models.items()}, sums=np.stack(sums).tolist())
        if args.output:
            with args.output.open('x') as out:
                json.dump(data, out, separators=(',', ':'))
                out.write('\n')
        else:
            assert json.loads(PATH.read_text()) == data
        report(data)
