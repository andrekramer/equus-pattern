"""Check the retention records and compare frozen rules with paired controls."""
import csv
from pathlib import Path

import numpy as np

from audit_switch import interval
import evaluate_retention as ev
import retention as rt
import switch as sw


def read():
    with Path(__file__).with_name('retention-scores.csv').open() as f:
        rows = list(csv.DictReader(f))
    result = {}
    for row in rows:
        method, case = row.pop('method'), row.pop('case')
        group = case, int(row.pop('phase')), method, int(row.pop('fit')), int(row.pop('seed'))
        assert group not in result
        order, length = ev.schedule(group[-1], case)[group[1]-1]
        assert row.pop('order') == order and int(row['length']) == length
        r = {k: int(v) if v else np.nan for k, v in row.items()}
        assert 0 <= r['first_idle'] <= r['max_idle'] <= rt.CHILDREN
        assert r['available'] <= r['inactive'] <= r['max_idle']*r['available']
        if group[3]:
            assert r['wake'] <= int(r['first_idle'] > 0)
            assert r['wake'] + r['later_wakes'] <= r['available']
        for key in ['before', 'first', 'eighth', 'early', 'final']:
            r[key] *= 100 / (sw.BEAT_COUNT * (sw.EARLY if key == 'early' else 1))
        r['idle'] = r['inactive'] / length
        r['off_switch'] = 100*r['later_wakes'] / (length-1)
        result[group] = r
    return result


def panel(data, method='learned', case='ABA', phases=(3,), fit=None):
    fits = [fit] if fit else [0] if method in ('ordinary', 'archive') else rt.FITS
    rows = [[data[case, phase, method, f, seed] for phase in phases for f in fits]
            for seed in ev.SEEDS]
    return {key: np.array([[r[key] for r in seed] for seed in rows]).mean(1)
            for key in rows[0][0]}


def report(data):
    assert len(data) == 102 * len(ev.SEEDS)
    fields = ['before', 'first', 'eighth', 'early', 'final', 'first_idle', 'idle',
              'max_idle', 'exact', 'wake', 'off_switch']
    print('Case phases method', *fields)
    for case in ('ABA', 'BBA', 'varied'):
        arms = ['ordinary', 'archive', 'learned']
        if case == 'ABA':
            arms += ['random_keep', 'random_time', 'initial']
        phases = [(1,), (2,), (3,)] if case != 'varied' else [(3, 4, 5)]
        for phase in phases:
            for method in arms:
                b = panel(data, method, case, phase)
                print(case, phase, method, *(f'{b[k].mean():.4f}' for k in fields))
            if phase[0] < 3:
                continue
            a = panel(data, 'learned', case, phase)
            for fit in rt.FITS:
                b = panel(data, 'learned', case, phase, fit)
                print(case, phase, fit, *(f'{b[k].mean():.4f}' for k in fields))
            for method in arms:
                if method != 'learned':
                    b = panel(data, method, case, phase)
                    print(case, 'learned minus', method,
                          *[k + ' ' + interval(a[k]-b[k]) for k in ['first', 'early']])
    for method in ['ordinary', 'archive', 'learned']:
        a, b = panel(data, method), panel(data, method, 'BBA')
        print(method, 'ABA minus BBA, first 24:', interval(a['early'] - b['early']))
    for case in ('ABA', 'varied'):
        r = [r for (c, phase, method, _, _), r in data.items()
             if c == case and method == 'learned' and phase >= 3]
        print(case, len(r), 'returns, exact', sum(x['exact'] for x in r),
              'promotions', sum(x['wake'] for x in r),
              'both', sum(x['exact'] * x['wake'] for x in r),
              'later promotions', sum(x['later_wakes'] for x in r),
              'of', sum(x['length']-1 for x in r))
        print('Idle at return, min / quartiles / max',
              np.percentile([x['first_idle'] for x in r], [0, 25, 50, 75, 100]))
    for method in ['learned', 'random_keep', 'random_time']:
        r = [r for (c, _, m, _, _), r in data.items() if c == 'ABA' and m == method]
        print(method, 'mean idle across ABA', np.mean([x['idle'] for x in r]),
              'total promotions', sum(x['wake'] + x['later_wakes'] for x in r))


if __name__ == '__main__':
    report(read())
