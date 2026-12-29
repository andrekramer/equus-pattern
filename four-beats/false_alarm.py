"""Replay a brief or lasting return to A, with one intervention at the surprise."""
import argparse
from copy import deepcopy
import csv
from pathlib import Path

import numpy as np

import experiment as ex
import retention as rt
import switch as sw


HORIZON = 24
# First seed, length of A, length of B. Both schedules end with the same fork.
SCHEDULES = {'main': (270000, 96, 96), 'repeat': (280000, 72, 120)}
ARMS = (('learned', 'lasting'), ('learned', 'brief'),
        ('hold', 'lasting'), ('hold', 'brief'), ('learned', 'steady'))
FIELDS = ('seed', 'fit', 'method', 'future', 'lag', 'correct_a', 'correct_b',
          'promoted', 'idle')


def seeds(schedule):
    start = SCHEDULES[schedule][0]
    return range(start, start + 64)


def rules():
    fits = rt.read_rules()
    assert tuple(f['seed'] for f in fits) == rt.FITS
    return np.array([f['rule'] for f in fits])


def continue_play(pop, promoted, batches, order, *, payoffs=None):
    """Record each already selected leader before playing the next batch."""
    leaders, events = [], []
    for x in batches:
        leaders.append(pop.p[:, 0].copy())
        events.append(np.stack([promoted, pop.idle.sum(axis=1)], axis=-1))
        score, promoted = pop.play(x, sw.partner(x, order))
        if payoffs is not None:
            payoffs.append(score.copy())
    return np.stack(leaders), np.stack(events)


def fork(seed, weights, lengths, *, payoff_log=None):
    """Copy the whole population, including both proposal streams, at each split."""
    train = np.random.default_rng([seed, 1])
    before = rt.Teams(seed, weights)
    for order in 'A'*lengths[0] + 'B'*lengths[1]:
        x = ex.phrases(train, ex.TRAIN, ex.BATCH)
        before.play(x, sw.partner(x, order))
    surprise = ex.phrases(train, ex.TRAIN, ex.BATCH)
    batches = [ex.phrases(train, ex.TRAIN, ex.BATCH) for _ in range(HORIZON)]

    paths = {}
    draws = surprise_pay = None
    for method, cue in [('learned', 'A'), ('hold', 'A'), ('learned', 'B')]:
        common = deepcopy(before)
        pay, called = common.play(surprise, sw.partner(surprise, cue), hold=method == 'hold')
        if method == 'hold':
            np.testing.assert_array_equal(pay, surprise_pay)
            np.testing.assert_array_equal(common.p[:, 0], before.p[:, 0])
            assert not called.any()
        elif cue == 'A':
            surprise_pay = pay
        futures = [('lasting', 'A'), ('brief', 'B')] if cue == 'A' else [('steady', 'B')]
        for future, order in futures:
            branch = deepcopy(common)
            log = None if payoff_log is None else []
            paths[method, future] = continue_play(branch, called, batches, order, payoffs=log)
            if payoff_log is not None:
                payoff_log[method, future] = np.stack(log)
            # Vacancy and ancestry can differ, but random draws must stay paired.
            state = (branch.rng.bit_generator.state, branch.scales.bit_generator.state)
            if draws is None:
                draws = state
            assert draws == state
        if cue == 'A':
            for a, b in zip(paths[method, 'lasting'], paths[method, 'brief']):
                np.testing.assert_array_equal(a[0], b[0])
    return paths


def panel(seed):
    return ex.phrases(np.random.default_rng([seed, 3]), ex.TEST, sw.TEST_SIZE)


def evaluate(leaders, held):
    """Score the same decisions twice. The two labels are available only offline."""
    response = ex.response('4', leaders.reshape(-1, rt.PARAMS))
    decisions = held @ response < 0
    counts = [(decisions == (held[:, sw.ORDERS[o]] > 0)).sum(axis=(1, 2)) for o in 'AB']
    assert np.all(counts[0] + counts[1] <= 3 * sw.BEAT_COUNT // 2)
    return np.stack(counts, axis=-1).reshape(*leaders.shape[:2], 2)


def rows(schedule):
    weights = rules()
    for seed in seeds(schedule):
        paths = fork(seed, weights, SCHEDULES[schedule][1:])
        held = panel(seed)
        for method, future in ARMS:
            leaders, events = paths[method, future]
            scores = evaluate(leaders, held)
            for j, fit in enumerate(rt.FITS):
                for lag in range(HORIZON):
                    yield (seed, fit, method, future, lag, *scores[lag, j], *events[lag, j])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schedule', choices=SCHEDULES, default='main')
    parser.add_argument('--output', type=Path, required=True, help='new CSV path')
    args = parser.parse_args()
    with args.output.open('x', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(rows(args.schedule))
    print('Wrote', args.output)
