"""Follow-up. Freeze learned timing rules and learn to rank three alternatives."""
import argparse
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import curiosity
import disagreement as game
import evaluate_disagreement as test
from disagreement import T, W, SLIP, LENGTH, PAIRS


FITS = tuple(range(180000, 196000, 1000))
SEEDS = range(200000, 200512)
INPUTS = ('d', 'd_squared', 'd_miss', 'd_repeat', 'd_usual', 'd_recent')
MODES = ('rank', 'permute', 'reverse', 'original')
RULES = Path(__file__).with_name('disagreement-ranking.json')
CSV = Path(__file__).with_name('disagreement-ranking.csv')


def timing():
    weights = test.policies()[:, game.CONDITIONS.index('blind')::len(game.CONDITIONS)].copy()
    weights[:, :, 1:3] = 0
    return weights


def order(seed, tag, n):
    rng = [np.random.default_rng([seed, side, tag]) for side in (0, 1)]
    return np.repeat([r.random((T, 3)).argsort(axis=1) for r in rng], n, axis=0)


def rank(seed, timing_rules, weights, modes='rank'):
    n = weights.shape[1]
    when = np.broadcast_to(timing_rules, weights.shape)
    assert not when[:, :, 1:3].any()
    w = weights.reshape(-1, 6)
    mode = np.tile(np.broadcast_to(modes, n), 2)
    assert np.isin(mode, MODES).all()
    reverse, permute, original = mode == 'reverse', mode == 'permute', mode == 'original'
    tie, shuffle = order(seed, 48, n), order(seed, 49, n)
    row = np.arange(2*n)

    def select(t, usual, votes, miss, repeat, recent, action):
        # The timing decision is complete before the ranking sees the votes.
        alternatives = (usual[:, None]+1+tie[:, t]) % 4
        d = votes[row[:, None], alternatives]/PAIRS
        d[permute] = np.take_along_axis(d[permute], shuffle[permute, t], axis=1)
        slope = (w[:, 0]+w[:, 2]*miss+w[:, 3]*repeat
                 + w[:, 4]*(votes[row, usual]/PAIRS)+w[:, 5]*(recent/W))
        score = d*(slope[:, None]+w[:, 1, None]*d)
        score[reverse] *= -1
        selected = alternatives[row, score.argmax(axis=1)]
        return np.where((action != usual) & ~original, selected, action)

    return game.practice(seed, when, redirect=select)


def fit(seed):
    frozen = timing()[:, [FITS.index(seed)]]

    def points(start, weights, condition, length):
        p = rank(start, frozen, weights, condition)
        _, hit = game.perform(start, p, SLIP, length)
        return (p.hits.sum(1)+hit.sum(1)).reshape(2, -1)

    return curiosity.fit((seed, 'rank', LENGTH), score=points)


def load():
    data = json.loads(RULES.read_text())
    assert data['inputs'] == list(INPUTS) and data['timing'] == list(game.FITS)
    assert [item['seed'] for item in data['fits']] == list(FITS)
    return np.stack([item['weights'] for item in data['fits']], axis=1)


def labels():
    return [(m, k) for k in FITS for m in MODES]


def evaluate(seed, weights):
    w, when = [np.repeat(v, len(MODES), axis=1) for v in weights]
    p = rank(seed, when, w, list(MODES)*len(FITS))
    # Omit fields that only make sense for a binary offer.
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
    print('Trained', len(results), 'pairs of ranking rules.')
