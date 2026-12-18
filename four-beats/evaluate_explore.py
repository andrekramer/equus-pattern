"""Test frozen timing rules on fresh duets and match their request counts."""
import argparse
import csv
from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import explore as learner


SEEDS = range(80000, 80512)
RATES = {'never': 0., 'sixteenth': 1/16, 'eighth': 1/8, 'quarter': 1/4}
CSV = Path(__file__).with_name('explore-runs.csv')
PAIRS = [(i, i+1) for i in SEEDS[::2]]


def policies():
    fits = learner.load()
    rules = {(entry['objective'], entry['seed']): entry['weights'] for entry in fits}
    for entry in fits:
        key = ('initial', entry['seed'])
        if key in rules:
            assert entry['initial'] == rules[key]
        rules[key] = entry['initial']
    return {k: np.array(v) for k, v in rules.items()}


def fixed(seed, rate):
    return np.stack([np.random.default_rng([seed, i, 3]).random(learner.B) < rate
                     for i in (0, 1)])


def shuffle(seed, mask):
    return np.stack([np.random.default_rng([seed, side, 55]).permutation(sequence)
                     for side, sequence in enumerate(mask)])


def digits(values):
    return ''.join(map(str, values))


def digest(notes, forecasts):
    # Commit to every pre-reveal prediction and played note without a large trace file.
    return sha256(np.hstack((notes, forecasts)).astype(np.uint8).tobytes()).hexdigest()[:24]


def pack(seed, labels, data):
    for i, (method, fit) in enumerate(labels):
        notes, forecasts, probes, changed, tables = (x[:, i] for x in data)
        both = np.all(forecasts == notes[::-1, 1:], axis=0)
        yield dict(seed=seed, method=method, fit=fit, alice=digits(tables[0]),
                   bob=digits(tables[1]), end=digits(notes[:, -1]),
                   correct=both.sum(), last=both[-learner.W:].sum(),
                   covered=int(all(len(set(row)) == 4 for row in notes[:, :-1])),
                   a_changed=changed[0].sum(), b_changed=changed[1].sum(),
                   a_mask=np.packbits(probes[0]).tobytes().hex(),
                   b_mask=np.packbits(probes[1]).tobytes().hex(),
                   trace=digest(notes, forecasts))


def run_pair(seeds):
    rules = policies()
    weights = np.stack(list(rules.values()), axis=1)
    active = [learner.duet(s, weights) for s in seeds]
    rows = []
    for which, seed in enumerate(seeds):
        rows.extend(pack(seed, rules, active[which]))
        controls = {(name, 0): fixed(seed, rate) for name, rate in RATES.items()}
        for j, (method, fit) in enumerate(rules):
            if method == 'initial':
                continue
            own = active[which][2][:, j]
            controls[method+'_shuffle', fit] = shuffle(seed, own)
            controls[method+'_other', fit] = active[1-which][2][:, j]
        masks = np.stack(list(controls.values()), axis=1)
        unused = np.zeros((2, len(controls), learner.DIM))
        rows.extend(pack(seed, controls, learner.duet(seed, unused, masks=masks)))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path, help='new CSV file')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    with args.output.open('x', newline='') as f, Pool(args.workers) as pool:
        writer = None
        for rows in pool.imap(run_pair, PAIRS):
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
                writer.writeheader()
            writer.writerows(rows)
