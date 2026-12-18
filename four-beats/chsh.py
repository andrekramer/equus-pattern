"""Inertial VSR for pairs playing CHSH, with an optional one-bit field."""
import argparse
import csv
from itertools import product
from pathlib import Path

import numpy as np

import experiment as ex


SEEDS = range(30000, 30256)
FIELDS = ('private', 'prepared', 'decoy', 'live')
METHODS = ('inertial', 'plain', 'random')
CHECKPOINTS = (1, 8, 24, 48, ex.GENERATIONS)
# Three four-entry policies. All 12 parameters are angles, no target turns.
ANGLES = 12
BOUNDS = tuple(np.full(ANGLES, c) for c in (-np.pi, np.pi, 0.6))
# Independent fair x, y, r, s, z. Used only to evaluate frozen plans.
PANEL = np.array(list(product(range(2), repeat=5)))


def decisions(plans, trials, field):
    """Rows are teams, columns are trials. No state persists between trials.

    Each four-bit block is a function of two bits in order 00, 01, 10, 11.
    Alice sees (x,r). Bob sees only (y,incoming). z is a fresh dummy question.
    """
    x, y, r, s, z = trials.T
    alice, write, bob = np.split(plans, 3, axis=1)
    a = alice[:, 2*x + r]
    if field == 'private':
        incoming = s
    elif field == 'prepared':
        incoming = r
    elif field == 'decoy':
        incoming = write[:, 2*z + r]
    elif field in ('live', 'flipped'):
        incoming = write[:, 2*x + r]
        if field == 'flipped':
            incoming = 1 - incoming
    else:
        raise ValueError(field)
    b = bob[np.arange(len(plans))[:, None], 2*y + incoming]
    return a, b


def wins(plans, trials, field):
    a, b = decisions(plans, trials, field)
    x, y = trials[:, :2].T
    return np.count_nonzero((a ^ b) == (x & y), axis=1)


def train(seed, field, method):
    """Selection sees just total wins on 32 fresh uniform trials per team."""
    data = np.random.default_rng([seed, 1])
    rng = np.random.default_rng([seed, 2])
    angles = rng.uniform(*BOUNDS[:2], (ex.SIZE, ANGLES))
    velocity = rng.normal(size=angles.shape)
    initial = (np.cos(angles) < 0).astype(np.int8)
    leaders, slots = [], []
    for g in range(ex.GENERATIONS):
        if g:
            # ex.vary wraps the first int(kind) entries. Here all are angles.
            ex.vary(rng, str(ANGLES), BOUNDS, angles, velocity, ex.SCALES[g-1], method)
        trials = data.integers(2, size=(ex.BATCH, 5))
        plans = (np.cos(angles) < 0).astype(np.int8)
        scores = wins(plans, trials, field)
        rank = np.argsort(-scores, kind='stable')
        leaders.append(plans[rank[0]])
        slots.append(int(rank[0]))
        angles, velocity = angles[rank], velocity[rank]
    return initial, np.array(leaders), slots


def bits(plan):
    return ''.join(map(str, plan))


def evaluate(seed, field, method, *, first_sources=None):
    # No evaluation feeds back into selection, including choice of generation.
    initial, leaders, slots = train(seed, field, method)
    opening = wins(initial, PANEL, field)
    scores = wins(leaders, PANEL, field)
    target = len(PANEL) if field == 'live' else 3 * len(PANEL) // 4
    hit = np.flatnonzero(scores == target)
    if first_sources is not None:
        if not len(hit):
            source = 'none'
        elif hit[0] == 0:
            source = 'initial'
        elif slots[hit[0]] < ex.KEEP:
            source = 'retained'
        elif method == 'random' or slots[hit[0]] >= ex.SIZE - 2:
            source = 'fresh'
        else:
            source = 'offspring'
        first_sources[field, method, source] += 1
    return dict(seed=seed, field=field, method=method,
                initial_wins=int(opening.sum()), initial_best=int(opening.max()),
                first_hit=int(hit[0] + 1) if len(hit) else 0,
                **{f'plan{g}': bits(leaders[g-1]) for g in CHECKPOINTS})


def run(seeds):
    for seed in seeds:
        for field, method in product(FIELDS, METHODS):
            yield evaluate(seed, field, method)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='new CSV file')
    parser.add_argument('--seed', type=int, help='one seed for a quick check')
    args = parser.parse_args()
    with args.output.open('x', newline='') as out:
        writer = None
        for row in run(SEEDS if args.seed is None else [args.seed]):
            if writer is None:
                writer = csv.DictWriter(out, fieldnames=row.keys(), lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)
