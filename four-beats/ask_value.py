"""Does a preference for valuable answers survive selection on live forecasts?"""
import argparse
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import answer_value as value
import curiosity
import disagreement as game
import evaluate_disagreement as test
import rank_disagreement as previous
from answer_value import FITS, LENGTH, PAIRS, SEEDS, SLIP, T, W, noise


INPUTS = ('bias', 'miss', 'repeat', 'recent', 'usual_disagreement', 'spread')
MODES = ('learned', 'shuffle', 'uniform', 'benefit', 'movement', 'relief', 'dispute')
RULES = Path(__file__).with_name('answer-value-rules.json')
CSV = Path(__file__).with_name('answer-value-runs.csv')


def predict(x, model, side):
    return np.einsum('ijk,ikl->ijl', x, model[side])


def strength(w, miss, repeat, recent, usual_d, estimates):
    return (w[:, 0]+w[:, 1]*miss+w[:, 2]*repeat+w[:, 3]*(recent/W)
            + w[:, 4]*(usual_d/PAIRS)+w[:, 5]*np.ptp(estimates, axis=1))


def best(scores, draw):
    """Use the same random order for exact ties, including the uniform policy."""
    return np.where(scores == scores.max(axis=1, keepdims=True), draw, -np.inf).argmax(axis=1)


def practice(seed, when, weights, model, modes='learned'):
    n = weights.shape[1]
    frozen = np.broadcast_to(when, weights.shape)
    assert not frozen[:, :, 1:3].any()
    w = weights.reshape(2*n, len(INPUTS))
    mode = np.tile(np.broadcast_to(modes, (n,)), 2)
    assert np.isin(mode, MODES).all()
    draw = noise(seed, n)
    shuffle = previous.order(seed, 53, n) if (mode == 'shuffle').any() else None
    row = np.arange(2*n)

    def choose(t, own, heard, tables, votes, miss, recent, action):
        usual = tables[row, 0, heard]
        ix = np.flatnonzero(usual != action)
        if not len(ix):
            return action
        x = value.features(tables[ix], votes[ix], own[ix], heard[ix], miss[ix], recent[ix])
        forecasts = predict(x, model, ix//n)
        estimate = forecasts[:, :, 0].copy()
        g = draw[ix, t]
        if shuffle is not None:
            scrambled = mode[ix] == 'shuffle'
            estimate[scrambled] = np.take_along_axis(estimate[scrambled],
                                                     shuffle[ix[scrambled], t], axis=1)
        u = usual[ix]
        beta = strength(w[ix], miss[ix], u == own[ix], recent[ix], votes[ix, u], estimate)
        chosen = (beta[:, None]*estimate+g).argmax(axis=1)
        if shuffle is not None or (mode[ix] != 'learned').any():
            for name, scores in zip(MODES[2:], (np.zeros_like(g), forecasts[:, :, 0],
                                   forecasts[:, :, 1], forecasts[:, :, 2], x[:, :, 1])):
                take = mode[ix] == name
                chosen[take] = best(scores[take], g[take])
        action[ix] = (u+1+chosen) % 4
        return action

    return game.practice(seed, frozen, picker=choose)


def fit(seed):
    when = previous.timing()[:, [FITS.index(seed)]]
    model = value.load()

    def points(start, weights, condition, length):
        p = practice(start, when, weights, model, condition)
        _, hit = game.perform(start, p, SLIP, length)
        return (p.hits.sum(1)+hit.sum(1)).reshape(2, -1)

    return curiosity.fit((seed, 'learned', LENGTH), score=points)


def load():
    data = json.loads(RULES.read_text())
    assert data['inputs'] == list(INPUTS) and data['timing'] == list(game.FITS)
    assert [item['seed'] for item in data['fits']] == list(FITS)
    return np.stack([item['weights'] for item in data['fits']], axis=1)


def labels():
    return [(mode, k) for k in FITS for mode in MODES]


def evaluate(seed, weights):
    rules, when, model = weights
    w, frozen = [np.repeat(v, len(MODES), axis=1) for v in (rules, when)]
    p = practice(seed, frozen, w, model, list(MODES)*len(FITS))
    return [{k: v for k, v in row.items() if k[2:] not in
             ('higher','reversed','accepted','flips','offers')}
            for row in test.records(seed, p, labels())]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='create new JSON, otherwise verify training')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    with Pool(args.workers) as pool:
        results = list(pool.imap(fit, FITS))
    data = dict(inputs=list(INPUTS), timing=list(game.FITS), fits=results)
    if args.output:
        with args.output.open('x') as out:
            json.dump(data, out, indent=2)
            out.write('\n')
    else:
        assert data == json.loads(RULES.read_text())
    print('Trained', len(results), 'pairs of rules.')
