"""Extra fits after seeing the variation across the first four equal-note searches."""
import argparse
import csv
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import explore as learner
import evaluate_explore as test


FITS = tuple(range(81000, 93000, 1000))
SEEDS = range(100000, 100512)
RULES = Path(__file__).with_name('explore-repeat.json')
CSV = Path(__file__).with_name('explore-repeat.csv')


def load(path=RULES):
    data = json.loads(path.read_text())
    assert data['inputs'] == list(learner.INPUTS)
    assert [(r['seed'], r['objective']) for r in data['fits']] == [(s, 'equal') for s in FITS]
    return data['fits']


def run(job):
    seed, fits = job
    weights = np.stack([f['weights'] for f in fits], axis=1)
    result = learner.duet(seed, weights)
    rows = list(test.pack(seed, [('equal', k) for k in FITS], result))
    schedules = {(m, 0): test.fixed(seed, test.RATES[m]) for m in ('never', 'eighth')}
    for i, k in enumerate(FITS):
        schedules['equal_shuffle', k] = test.shuffle(seed, result[2][:, i])
    unused = np.zeros((2, len(schedules), learner.DIM))
    controls = learner.duet(seed, unused, masks=np.stack(list(schedules.values()), axis=1))
    return rows + list(test.pack(seed, schedules, controls))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--write', action='store_true', help='create new files, otherwise verify')
    args = parser.parse_args()
    with Pool(args.workers) as pool:
        fits = list(pool.imap(learner.fit, [(i, 'equal') for i in FITS]))
        if args.write:
            with RULES.open('x') as f:
                json.dump(dict(inputs=learner.INPUTS, fits=fits), f, indent=2)
                f.write('\n')
        else:
            assert fits == load()
        print('Twelve repeat fits complete', flush=True)
        runs = pool.imap(run, ((seed, fits) for seed in SEEDS))
        if args.write:
            with CSV.open('x', newline='') as out:
                writer = None
                for rows in runs:
                    if writer is None:
                        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
                        writer.writeheader()
                    writer.writerows(rows)
        else:
            with CSV.open(newline='') as src:
                reader = csv.DictReader(src)
                for rows in runs:
                    for row in rows:
                        assert next(reader) == {k: str(v) for k, v in row.items()}
                assert next(reader, None) is None
        print('Repeat complete')
