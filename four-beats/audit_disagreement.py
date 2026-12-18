"""Summaries and crossed bootstrap for the disagreement tests and decision forks."""
import csv

import numpy as np

import evaluate_disagreement as test
import fork_disagreement as fork
from disagreement import FITS, T, LENGTH, PAIRS
from evaluate_disagreement import SEEDS


class Paired:
    """Use the same resampled searches and starts on both sides of every contrast."""
    def __init__(self, fits=FITS, starts=SEEDS):
        rng = np.random.default_rng(419)
        def draws(n):
            return rng.multinomial(n, np.full(n, 1/n), 10000)/n
        self.fits, self.starts = draws(len(fits)), draws(len(starts))

    def means(self, a):
        return np.einsum('ij,ij->i', self.fits @ a, self.starts)

    def interval(self, a, count=None):
        if count is None:
            estimate, trials = a.mean(), self.means(a)
        else:
            estimate, trials = a.sum()/count.sum(), self.means(a)/self.means(count)
        low, high = np.quantile(trials, [.025, .975])
        return f'{estimate:+.3f} [{low:+.3f}, {high:+.3f}]'


def load(path=test.CSV, labels=None, seeds=SEEDS):
    if labels is None:
        labels = test.keys()
    with path.open(newline='') as src:
        reader = csv.DictReader(src)
        rows = [[next(reader) for _ in labels] for seed in seeds]
        assert next(reader, None) is None
    for seed, group in zip(seeds, rows):
        assert [(int(r['seed']), r['method'], int(r['fit'])) for r in group] == [
            (seed, method, k) for method, k in labels]
    rows = [r for group in rows for r in group]
    shape = (len(seeds), len(labels), 2)
    tabs = np.array([[r[s+'_table'] for s in 'ab'] for r in rows]).reshape(shape)
    full = (tabs[:, :, 0] == tabs[:, :, 1]).astype(float)
    varied = np.array([len(set(r['a_table'])) > 1 for r in rows]).reshape(shape[:2])
    data = dict(full=full, varied=full*varied)
    for key in rows[0]:
        if key.startswith('a_') and key not in ('a_trace', 'a_table'):
            col = np.array([[int(r[s+key[1:]]) for s in 'ab'] for r in rows]).reshape(shape)
            data[key[2:]] = col.mean(axis=2)
    for item in ('equal', 'after_hit'):
        assert np.all(data[item] <= data['changes'])
    if 'accepted' in data:
        assert np.all(data['accepted'] <= data['higher'])
    data['total'] = (data['practice']+data['slip'])/(T+LENGTH)
    data['quiet'] = (data['practice']+data['clean'])/(T+LENGTH)
    data['practice'] /= T
    data['slip'] /= LENGTH
    result = {}
    for name in dict.fromkeys(k for k, _ in labels):
        ix = [i for i, (k, _) in enumerate(labels) if k == name]
        result[name] = {k: a[:, ix].T for k, a in data.items()}
    for k in ('same_count', 'same_times'):
        if k in result:
            np.testing.assert_array_equal(result[k]['changes'], result['own']['changes'])
    return result


def summaries(g, boot):
    print('Method      practice   slip  total  quiet  all16 varied changes  D gap (%)')
    for name, x in g.items():
        nums = [100*x[k].mean() for k in ('practice','slip','total','quiet','full','varied')]
        nums += [x['changes'].mean(), 100*x['gap'].sum()/max(1, x['changes'].sum())/(3*PAIRS)]
        print(name.ljust(12), *(f'{v:6.2f}' for v in nums))
    own = g['own']
    for name in g:
        if name != 'own':
            print('Own vs', name, 'pp total, slip, full', *(boot.interval(
                100*(own[k]-g[name][k])) for k in ['total','slip','full']))
    for key in ('offers','changes','after_hit','flips','higher','accepted','reversed','equal'):
        print(key, int(2*own[key].sum()))
    for prefix, count in [('', 'changes'), ('equal_', 'equal')]:
        print(count, 'D advantage pp', boot.interval(100*own[prefix+'gap']/(3*PAIRS), own[count]))
    print('Acceptance pp vs exchanged where alternative more disputed',
          boot.interval(100*(own['accepted']-own['reversed']), own['higher']))


def forks(own, boot):
    with fork.CSV.open() as f:
        labels = f.readline().strip().split(',')
        x = np.loadtxt(f, delimiter=',', dtype=int).T
    d = dict(zip(labels, x))
    fit, start = np.searchsorted(FITS, d['fit']), d['seed']-SEEDS.start
    assert np.array_equal(np.array(FITS)[fit], d['fit'])
    assert ((start >= 0) & (start < len(SEEDS))).all()
    assert ((d['beat'] >= 1) & (d['beat'] < T)).all()
    assert (np.sort([d[k] for k in ['usual','chosen','alt1','alt2']], axis=0)
            == np.arange(4)[:, None]).all()
    def agg(values):
        a = np.zeros((len(FITS), len(SEEDS)))
        np.add.at(a, (fit, start), values)
        return a
    n = agg(1)
    assert np.all((2*own['changes']-n >= 0) & (2*own['changes']-n <= 2))
    print('Answerable departures', int(n.sum()), 'excluding', int(2*own['changes'].sum()-n.sum()))
    print('Mean scores and losses', {k: round(float(d[k].mean()), 4)
          for k in ('score','score1','score2','stay','lost','lost1','lost2')})
    def contrast(k):
        return agg(d[k]-.5*(d[k+'1']+d[k+'2']))
    gain, information = contrast('score'), contrast('lost')
    print('Selected minus two alternatives, hits', boot.interval(gain, n))
    print('Selected minus usual, hits', boot.interval(agg(d['score']-d['stay']), n))
    print('Loss from masking answer, hits', boot.interval(agg(d['lost']), n))
    print('Excess loss vs other two, hits', boot.interval(information, n))
    print('fit / n / D gap (pp) / chosen score gain / excess loss')
    for i, seed in enumerate(FITS):
        events = int(n[i].sum())
        if events:
            print(seed, events, *np.round([
                100*own['gap'][i].sum()/own['changes'][i].sum()/(3*PAIRS),
                gain[i].sum()/events, information[i].sum()/events], 3))
        else:
            print(seed, 0, 'no departures')
    # Exploratory reading of all three potential questions at each fork.
    votes = np.stack([d[k] for k in ('d_chosen', 'd_alt1', 'd_alt2')])
    most = votes == votes.max(axis=0)
    for k in ('score', 'lost'):
        y = np.stack([d[k+s] for s in ('','1','2')])
        advantage = (most*y).sum(axis=0)/most.sum(axis=0)-y.mean(axis=0)
        print('Most disputed vs uniform', k, boot.interval(agg(advantage), n))


def ranking():
    import rank_disagreement as rank

    g = load(rank.CSV, rank.labels(), rank.SEEDS)
    boot = Paired(rank.FITS, rank.SEEDS)
    own = g['rank']
    print('Follow-up   practice  slip  total  quiet  all16 varied changes')
    for name, x in g.items():
        nums = [100*x[k].mean() for k in ('practice','slip','total','quiet','full','varied')]
        print(name.ljust(12), *(f'{v:6.2f}' for v in nums), f"{x['changes'].mean():.3f}")
        if name != 'rank':
            print('Rank vs', name, 'pp total, slip, full', *(boot.interval(
                100*(own[k]-x[k])) for k in ['total','slip','full']))
        for prefix, count in [('', 'changes'), ('equal_', 'equal')]:
            print(count, int(2*x[count].sum()), 'D advantage pp',
                  boot.interval(100*x[prefix+'gap']/(3*PAIRS), x[count]))
    print('fit / n / D gap (pp) / score gain over permutation (pp) / all 16 gain (pp)')
    for i, fit in enumerate(rank.FITS):
        events = own['changes'][i].sum()
        print(fit, int(2*events), *np.round([
              100*own['gap'][i].sum()/events/(3*PAIRS) if events else np.nan,
              *[100*(own[k][i]-g['permute'][k][i]).mean() for k in ('total','full')]], 3))


if __name__ == '__main__':
    groups = load()
    paired = Paired()
    summaries(groups, paired)
    forks(groups['own'], paired)
    ranking()
