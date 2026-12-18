"""Summarise the curiosity experiments. Resample matched fits and starts, not beats."""
import argparse
import csv
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

import curiosity as game
import evaluate_curiosity as test


def load(long=False):
    length = (4 if long else 1)*game.T
    seeds = test.LONG_SEEDS if long else test.SEEDS
    path = test.CSV.with_name('curiosity-long-runs.csv') if long else test.CSV
    groups = defaultdict(list)
    with path.open(newline='') as src:
        for row in csv.DictReader(src):
            key = (row['method'], int(row['fit']))
            assert int(row['seed']) == seeds[len(groups[key])]
            groups[key].append(row)
    assert set(groups) == set(test.keys())
    data = {}
    for method in dict.fromkeys(k for k, _ in test.keys()):
        fits = game.FITS if (method, 0) not in groups else (0,)
        rows = [groups[method, k] for k in fits]
        assert all(len(items) == len(seeds) for items in rows)
        def integers(field):
            return np.array([[[int(r[s+'_'+field]) for s in 'ab'] for r in items] for items in rows])
        a = np.array([[r['a_table'] for r in items] for items in rows])
        b = np.array([[r['b_table'] for r in items] for items in rows])
        varied = np.array([[len(set(x)) > 1 for x in array] for array in a])
        stats = dict(full=(a == b).astype(float), responsive=((a == b) & varied).astype(float))
        raw = {}
        for field in ('practice', 'clean', 'slip', 'changes', 'offered', 'sought',
                      'unseen', 'switched', 'reverse', 'away'):
            v = integers(field)
            assert np.all((0 <= v) & (v <= (length if field in ('clean', 'slip') else game.T)))
            raw[field] = v
            stats[field] = v.mean(axis=2)
        for x, y in [('sought', 'offered'), ('sought', 'changes'), ('unseen', 'sought'),
                     ('switched', 'offered'), ('away', 'reverse')]:
            assert np.all(raw[x] <= raw[y])
        if method in game.CONDITIONS:
            for name in ('hidden', 'removed', 'sham'):
                stats[name] = integers(name).mean(axis=2)
            assert np.all(integers('hidden') <= raw['sought'])
            assert np.all(raw['sought'] - integers('hidden') <= 1)
            untouched = integers('hidden') == 0
            for v in ('removed', 'sham'):
                np.testing.assert_array_equal(integers(v)[untouched], raw['slip'][untouched])
                stats[v] /= length
        stats['total'] = (stats['practice']+stats['slip'])/(game.T+length)
        stats['quiet'] = (stats['practice']+stats['clean'])/(game.T+length)
        stats['practice'] /= game.T
        stats['slip'] /= length
        stats['clean'] /= length
        data[method] = stats
        if method.endswith('_shuffle'):
            regular = method.split('_')[0]
            for i, k in enumerate(game.FITS):
                for row, other in zip(rows[i], groups[regular, k]):
                    for side in 'ab':
                        assert row[side+'_changes'] == other[side+'_changes']
    return data


class Paired:
    """Crossed bootstrap of the two matched sampling units."""
    def __init__(self):
        rng = np.random.default_rng(118)
        n, m = len(game.FITS), len(test.SEEDS)
        self.fits = rng.multinomial(n, np.full(n, 1/n), 10000)/n
        self.starts = rng.multinomial(m, np.full(m, 1/m), 10000)/m

    def means(self, a):
        return np.einsum('ij,ij->i', self.fits @ a, self.starts)

    def contrast(self, a, b):
        return interval((a-b).mean(), self.means(a-b))

    def rate_gap(self, a, b, key='sought'):
        left = self.means(a['sought'])/self.means(a['offered'])
        right = self.means(b[key])/self.means(b['offered'])
        return interval(rate(a)-rate(b, key), left-right)


def interval(estimate, trials):
    low, high = np.quantile(100*trials, [.025, .975])
    return f'{100*estimate:+.3f} [{low:+.3f}, {high:+.3f}]'


def rate(g, x='sought', y='offered'):
    return g[x].sum()/g[y].sum()


def report(g, boot):
    print('condition           practice  clean   slip    total   quiet   all16  varied  '
          'changes offers   take%   new   swap%  away%')
    for name, x in g.items():
        values = [100*x[k].mean() for k in ('practice','clean','slip','total','quiet','full','responsive')]
        values += [x['changes'].mean(), x['offered'].mean(), 100*rate(x), x['unseen'].mean(),
                   100*rate(x, 'switched'), 100*rate(x, 'away','reverse')]
        print(name.ljust(20), *(f'{v:6.2f}' for v in values))
    trained = g['slipping']
    print('Selection rate vs reliable training (pp)', boot.rate_gap(trained, g['reliable']))
    print('Selection rate vs swapped inputs, same decisions (pp)',
          boot.rate_gap(trained, trained, 'switched'))
    for name in ('never', 'reliable', 'slipping_shuffle', 'slipping_swap', 'eighth'):
        for k in ('total', 'slip', 'full'):
            print(k, 'vs', name, boot.contrast(trained[k], g[name][k]))
    for k in ('offered', 'sought', 'unseen', 'hidden', 'changes'):
        print(k, 'both sides', int(2*trained[k].sum()))
    print('Observed / random holes / targeted holes in %',
          [round(100*trained[k].mean(), 4) for k in ('slip','sham','removed')])
    print('Random minus targeted', boot.contrast(trained['sham'], trained['removed']))
    print('fit, offers, take%, exchanged%, full%, total gain vs never, vs shuffled')
    for i, fit in enumerate(game.FITS):
        offer = trained['offered'][i].mean()
        print(fit, *np.round([offer, 100*trained['sought'][i].mean()/offer,
              100*trained['switched'][i].mean()/offer, 100*trained['full'][i].mean(),
              100*(trained['total'][i]-g['never']['total'][0]).mean(),
              100*(trained['total'][i]-g['slipping_shuffle']['total'][i]).mean()], 3))


def cross(seed):
    """Run the original and longer-trained rules on the very same long test starts."""
    w = np.concatenate([test.policies(), test.policies(4*game.T)], axis=1)
    p = game.practice(seed, w)
    _, performance = game.perform(seed, p, game.SLIP, 4*game.T)
    def paired(x):
        # learner, horizon used for training, fit, reliable/slipping
        return x.reshape(2, 2, len(game.FITS), 2)[:, :, :, 1].mean(axis=0)
    scores = []
    for steps in (game.T, 4*game.T):
        correct = p.hits.sum(axis=1)+performance[:, :steps].sum(axis=1)
        scores.append(paired(correct/(game.T+steps)))
    previous_hit = np.column_stack([np.zeros(len(p.hits), bool), p.hits[:, :-1]])
    probes = p.offered & p.changes
    return np.stack(scores+[paired(probes.sum(axis=1)), paired((probes & previous_hit).sum(axis=1))])


def compare(boot, workers, long):
    with Pool(workers) as pool:
        stats = np.stack(list(pool.imap(cross, test.LONG_SEEDS)), axis=-1)
    np.testing.assert_allclose(stats[1, 1], long['slipping']['total'])
    for length, (a, b) in zip((96, 384), stats[:2]):
        print(length, 'beats, original and long training, total %', 100*a.mean(), 100*b.mean(),
              'long minus original', boot.contrast(b, a))
    print('Gap choices after a correct prediction, counts / total (two training horizons)')
    print(2*stats[3].sum(axis=(1, 2)), 2*stats[2].sum(axis=(1, 2)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cross', action='store_true', help='replay both horizons on the new starts')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    boot = Paired()
    for follow in (False, True):
        print('Long follow-up' if follow else 'Original')
        groups = load(follow)
        report(groups, boot)
    if args.cross:
        compare(boot, args.workers, groups)
