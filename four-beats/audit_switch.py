"""Replay order-change leaders independently and compare paired runs by seed."""
import csv
from pathlib import Path

import numpy as np

import audit
import experiment as ex
import switch as sw


def replay(rows):
    """Rebuild both orders from the cue sequence, including the transition shock."""
    keys = {(s, k, m, v, h, i+1) for k, m, v, h in sw.conditions()
            for s in sw.SEEDS for i, order in enumerate(h) if order != '-'}
    previous = {}
    for r in sorted(rows, key=lambda row: row['phase']):
        s, k, i = int(r['seed']), r['kind'], int(r['phase'])
        group = s, k, r['schedule'], r['method'], r['history']
        keys.remove((*group, i))
        assert r['history'][i-1] == r['order']
        x = ex.phrases(np.random.default_rng([s, 3]), ex.TEST, sw.TEST_SIZE)
        cues = np.vstack((x, ex.SIGNS))
        target = cues if r['order'] == 'A' else np.roll(cues, 2, axis=1)
        gap = target > 0
        p = np.fromstring(r['parameters'], sep=' ')
        if k == 'delay6':
            # Independent shift register, reading before the current cue goes in.
            state = np.zeros((len(cues), 6))
            y = []
            for cue in np.hstack((cues, np.zeros_like(cues))).T:
                y.append((state*p).sum(axis=1))
                state = np.column_stack((cue, state[:, :-1]))
            play = np.stack(y[4:], axis=1) < 0
        else:
            play = audit.stream(k, p, cues) < 0
        correct = play == gap
        n = sw.TEST_SIZE
        score = correct[:n].sum()
        assert score == int(r['g96'])
        assert ((~play & gap)[:n]).sum() == int(r['missed'])
        assert ((play & ~gap)[:n]).sum() == int(r['interrupted'])
        assert (score >= .99*sw.BEAT_COUNT and correct[n:].all()) == bool(int(r['passed']))
        if group in previous:
            assert np.sum(previous[group] == gap[:n]) == int(r['before'])
        else:
            assert not r['before']
        previous[group] = play[:n]
        assert int(r['best_six_A']) >= np.sum(play[:n] == (x > 0))
    assert not keys
    print('Replayed', len(rows), 'final leaders and checked all transitions.')


def block(rows, kind, schedule, method, phase, history='ABA'):
    group = sorted((r for r in rows if
                    (r['kind'], r['schedule'], r['method'], int(r['phase']), r['history'])
                    == (kind, schedule, method, phase, history)), key=lambda r: int(r['seed']))
    assert [int(r['seed']) for r in group] == list(sw.SEEDS)
    result = {}
    for name in list(group[0])[7:-1]:
        if not group[0][name]:
            continue
        values = np.array([int(r[name]) for r in group])
        if name not in ('sustained90', 'passed', 'missed', 'interrupted'):
            panels = {'first24': sw.EARLY, 'total': sw.LENGTH}.get(name, 1)
            values = 100 * values / (sw.BEAT_COUNT*panels)
        result[name] = values
    return result


def interval(values):
    draws = np.random.default_rng(1123).choice(values, (20000, len(values))).mean(axis=1)
    low, high = np.quantile(draws, [.025, .975])
    return f'{values.mean():+.2f} [{low:+.2f}, {high:+.2f}]'


def report(rows):
    fields = ['before', 'g1', 'g8', 'g24', 'g48', 'g96', 'first24', 'total',
              'best_six_A', 'best_saved_A', 'missed', 'interrupted']
    print('kind schedule velocity history block', *fields, 'median90 reached90 passed99')
    for kind, schedule, method, history in sw.conditions():
        for i in ([1, 2, 3] if history == 'ABA' else [2, 3] if history == 'BBA' else [3]):
            b = block(rows, kind, schedule, method, i, history)
            times = b['sustained90']
            med = np.median(times)
            print(kind, schedule, method, history, i,
                  *[f'{b[f].mean():.2f}' if f in b else '-' for f in fields],
                  med if med <= sw.LENGTH else '-', sum(times <= sw.LENGTH), sum(b['passed']))
    print('Paired differences in accuracy, percentage points [95% interval]')
    for schedule in ('mixed', 'archive'):
        def get(method, phase=3, history='ABA', metric='first24'):
            return block(rows, '4', schedule, method, phase, history)[metric]

        def savings(method):
            return get(method) - get(method, history='BBA')

        for phase in (2, 3):
            delta = get('inertial', phase) - get('plain', phase)
            print(schedule, 'momentum, first 24, block', phase, interval(delta))
        for method in ('inertial', 'plain'):
            print(schedule, method, 'return minus first A after BB', interval(savings(method)))
            print(schedule, method, 'return minus fresh A',
                  interval(get(method) - get(method, history='--A')))
            print(schedule, method, 'first update, return minus first A after BB',
                  interval(get(method, metric='g1') - get(method, history='BBA', metric='g1')))
        print(schedule, 'momentum effect on savings', interval(savings('inertial') - savings('plain')))
    for method in ('inertial', 'plain'):
        for phase in (2, 3):
            mixed = block(rows, '4', 'mixed', method, phase)
            stored = block(rows, '4', 'archive', method, phase)
            cool = block(rows, '4', 'cool', method, phase)
            for metric in ('g1', 'first24', 'g96'):
                print(method, phase, metric, 'archive minus mixed', interval(stored[metric]-mixed[metric]),
                      'mixed minus cool', interval(mixed[metric]-cool[metric]))


if __name__ == '__main__':
    with Path(__file__).with_name('switch-scores.csv').open() as source:
        records = list(csv.DictReader(source))
    replay(records)
    report(records)
