"""Record paired practice and test errors for the Four Beats readiness study."""
import argparse
import csv
from pathlib import Path

import numpy as np

import false_alarm as fa
import retention as rt
import switch as sw


START = {'main': 610000, 'repeat': 620000}
SIZE = 384
METHODS = ('hold', 'learned')
FUTURES = ('brief', 'lasting')
PRACTICE = int(2 * rt.SCALE * fa.HORIZON)
TEST = sw.BEAT_COUNT * fa.HORIZON
ARCHIVE = Path(__file__).with_name('readiness.csv')
FIELDS = ('schedule', 'seed', 'fit', 'method', 'future',
          'practice_errors', 'first_test_errors', 'test_errors')


def seeds(schedule):
    return range(START[schedule], START[schedule] + SIZE)


def practice_errors(payoffs):
    """Each balanced batch has 64 gaps. Net entries equal hits minus false entries."""
    return np.sum((1 - np.asarray(payoffs)) * rt.SCALE, axis=0).astype(int)


def history(schedule, seed, weights):
    payoffs = {}
    paths = fa.fork(seed, weights, fa.SCHEDULES[schedule][1:], payoff_log=payoffs)
    held = fa.panel(seed)
    for method in METHODS:
        for future in FUTURES:
            leaders, _ = paths[method, future]
            errors = sw.BEAT_COUNT - fa.evaluate(leaders, held)[..., int(future == 'brief')]
            practice = practice_errors(payoffs[method, future])
            for j, fit in enumerate(rt.FITS):
                yield (schedule, seed, fit, method, future,
                       practice[j], errors[0, j], errors[:, j].sum())


def generate(path, *, ranges=None):
    if ranges is None:
        ranges = {name: seeds(name) for name in START}
    weights = fa.rules()
    with path.open('x', newline='') as dst:
        writer = csv.writer(dst, lineterminator='\n')
        writer.writerow(FIELDS)
        for schedule, sample in ranges.items():
            for n, seed in enumerate(sample, 1):
                writer.writerows(history(schedule, seed, weights))
                if n % 64 == 0:
                    dst.flush()
                    print(schedule, n, 'histories', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='new CSV path')
    generate(parser.parse_args().output)
