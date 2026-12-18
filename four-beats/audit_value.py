"""Paired comparisons of predicted answer value, its use and live performance."""
import csv
import json

import numpy as np

import answer_value as value
import ask_value as ask
import audit_disagreement as audit
import fork_value as fork
from answer_value import FITS, SEEDS, T, LENGTH, PAIRS, TARGETS


def load():
    live = audit.load(ask.CSV, ask.labels(), SEEDS)
    with fork.CSV.open() as src:
        columns = src.readline().strip().split(',')
        raw = np.loadtxt(src, delimiter=',')
    d = dict(zip(columns, raw.T))
    for name in ('fit','seed','side','beat','usual', *ask.MODES):
        assert np.array_equal(d[name], d[name].astype(int))
        d[name] = d[name].astype(int)
    i, j = np.searchsorted(FITS, d['fit']), d['seed']-SEEDS.start
    assert np.array_equal(np.array(FITS)[i], d['fit'])
    assert ((0 <= j) & (j < len(SEEDS))).all()
    assert ((0 < d['beat']) & (d['beat'] < T)).all()
    assert len(set(zip(i, j, d['side'], d['beat']))) == len(i)
    for name in ('d', *TARGETS, 'answer', 'score', *['pred_'+k for k in TARGETS]):
        d[name+'_all'] = np.column_stack([d[name+str(num)] for num in (1,2,3)])
    assert (np.abs(d['benefit_all']) <= d['movement_all']).all()
    assert (d['movement_all'] <= LENGTH).all()
    assert (np.abs(d['relief_all']) <= PAIRS).all()
    for name in ask.MODES:
        assert ((d[name] >= 1) & (d[name] <= 3)).all()
    for name in TARGETS+('dispute',):
        y = d['d_all' if name == 'dispute' else 'pred_'+name+'_all']
        assert (select(d, name, y) == y.max(axis=1)).all()
    # The actually played option must reproduce the questioner's score.
    with ask.CSV.open() as src:
        uniform = [r for r in csv.DictReader(src) if r['method'] == 'uniform']
    for side, prefix in enumerate(('a_', 'b_')):
        subset = d['side'] == side
        count = np.zeros((len(FITS), len(SEEDS)))
        np.add.at(count, (i[subset], j[subset]), 1)
        def field(name):
            return np.array([int(r[prefix+name]) for r in uniform]).reshape(len(SEEDS), -1).T
        missing = field('changes')-count
        assert ((missing == 0) | (missing == 1)).all()
        total = field('practice')+field('slip')
        np.testing.assert_array_equal(select(d, 'uniform', d['score_all'])[subset],
                                      total[i[subset], j[subset]])
    return live, d, (i, j)


def select(d, name, values):
    return values[np.arange(len(values)), d[name]-1]


class Comparisons:
    def __init__(self):
        self.live, self.data, self.ix = load()
        self.boot = audit.Paired(FITS, SEEDS)
        self.count = self.aggregate(1)

    def aggregate(self, values):
        a = np.zeros((len(FITS), len(SEEDS)))
        np.add.at(a, self.ix, values)
        return a

    def interval(self, delta):
        return self.boot.interval(self.aggregate(delta), self.count)

    def live_report(self):
        g, boot = self.live, self.boot
        print('Live        changes practice    slip  combined  quiet   all16  varied')
        for name, x in g.items():
            pct = [100*x[k].mean() for k in ('practice','slip','total','quiet','full','varied')]
            print(name.ljust(10), f"{x['changes'].mean():7.3f}", *(f'{z:7.3f}' for z in pct))
        for a, b in [('learned','shuffle'), *[(m, 'uniform') for m in ask.MODES if m != 'uniform']]:
            print(a, 'vs', b, 'pp total, performance, full', *(boot.interval(
                100*(g[a][key]-g[b][key])) for key in ('total','slip','full')))

    def report(self):
        d = self.data
        print('Forks', len(self.ix[0]), 'last beat excluded',
              int(2*self.live['uniform']['changes'].sum()-self.count.sum()))
        print('Counts per fit', self.count.sum(axis=1).astype(int))
        means = np.array([s['average'] for s in json.loads(value.MODEL.read_text())['sides']])
        for k, name in enumerate(TARGETS):
            pred, y = d['pred_'+name+'_all'], d[name+'_all']
            const = means[d['side'], k, None]
            mse = ((y-pred)**2).mean(axis=1)
            baseline = ((y-const)**2).mean(axis=1)
            print(name, 'means predicted, actual, MSE constant, fitted, reduction (%)',
                  *np.round([pred.mean(), y.mean(), baseline.mean(), mse.mean(),
                             100*(1-mse.mean()/baseline.mean())], 5))
            print('MSE saved', self.interval(baseline-mse))
        print('Positive beta %', self.interval(100*(d['beta'] > 0)))
        print('Learned picked the estimated best %',
              self.interval(100*(d['learned'] == d['benefit'])))
        print('Learned estimated value vs uniform', self.interval(
              select(d, 'learned', d['pred_benefit_all'])-d['pred_benefit_all'].mean(axis=1)))
        for name in ('benefit','movement','relief','score'):
            y = d[name+'_all']
            print(name, 'uniform expectation', round(y.mean(), 5))
            for m in ask.MODES:
                v = select(d, m, y)
                print(m.ljust(10), f'{v.mean():8.4f}', self.interval(v-y.mean(axis=1)))
            if name == 'benefit':
                for m in ('movement','dispute','relief'):
                    print('directed vs', m, self.interval(select(d,'benefit',y)-select(d,m,y)))
                for i in range(2):
                    sub = d['side'] == i
                    print('Alice' if i == 0 else 'Bob', sub.sum(), 'actual, directed',
                          y[sub].mean(), select(d, 'benefit', y)[sub].mean())
                print('Uniform positive/negative/unchanged-net %',
                      100*np.array([(y > 0).mean(), (y < 0).mean(), (y == 0).mean()]))
        print('Benefit by fit, directed minus uniform', np.round(self.aggregate(
              select(d, 'benefit', d['benefit_all'])-d['benefit_all'].mean(axis=1)).sum(axis=1)
              / np.maximum(1, self.count.sum(axis=1)), 3))


if __name__ == '__main__':
    panel = Comparisons()
    panel.live_report()
    panel.report()
