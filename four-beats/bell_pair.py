"""Search for CHSH measurement settings with four free Bloch angles.

Only the referee computes probabilities. The optimizer gets a single score per
pair of players. Zero shots means exact expected feedback (a simulator control).
"""
import argparse
import csv
from pathlib import Path

import numpy as np

import experiment as ex


SEEDS = range(40000, 40256)
METHODS = ('inertial', 'plain', 'random')
SHOTS = (32, 4096, 262144, 0)
ARMS = [('bell', n, m) for n in SHOTS for m in METHODS] + [('dephased', 0, 'inertial')]
CHECKPOINTS = (1, 8, 24, 48, ex.GENERATIONS)
LABELS = ('a0', 'a1', 'b0', 'b1')
BOUNDS = tuple(np.full(len(LABELS), v) for v in (-np.pi, np.pi, 0.6))


def basis(theta):
    """Rows are the two real measurement bras for one local setting."""
    c, s = np.cos(theta / 2), np.sin(theta / 2)
    return np.stack((c, s, -s, c), axis=-1).reshape(theta.shape + (2, 2))


def joint(angles, state='bell'):
    """Born probabilities indexed by team, x, y, Alice's bit, Bob's bit.

    Project |00> and |11> separately into independently chosen local bases.
    For Phi+ add their amplitudes before squaring. In the incoherent control
    the source instead draws either product state with equal probability.
    """
    a = basis(angles[:, :2])[:, :, None, :, None, :]
    b = basis(angles[:, 2:])[:, None, :, None, :, :]
    u = a[..., 0] * b[..., 0]
    v = a[..., 1] * b[..., 1]
    if state == 'bell':
        return (u + v)**2 / 2
    if state == 'dephased':
        return (u**2 + v**2) / 2
    raise ValueError(state)


def win_cells(angles, state):
    """Equal bits win except on 11, where opposite bits win."""
    p = joint(angles, state)
    win = p[..., 0, 0] + p[..., 1, 1]
    win[:, 1, 1] = p[:, 1, 1, 0, 1] + p[:, 1, 1, 1, 0]
    return np.clip(win.reshape(len(angles), 4), 0., 1.)


def train(seed, state, shots, method):
    """Paired starts and questions. Re-score every parent on every round."""
    search = np.random.default_rng([seed, 2])
    measure = np.random.default_rng([seed, 3])
    if shots:
        questions = np.random.default_rng([seed, 1]).multinomial(
            shots, np.full(4, .25), size=ex.GENERATIONS)
    angles = search.uniform(*BOUNDS[:2], (ex.SIZE, len(LABELS)))
    velocity = search.normal(size=angles.shape)
    leaders = []
    for g in range(ex.GENERATIONS):
        if g:
            # All four entries are angles, so wrap all four as in the duet.
            ex.vary(search, '4', BOUNDS, angles, velocity, ex.SCALES[g-1], method)
        cells = win_cells(angles, state)
        if shots:
            # Sufficient statistics for independent shots, no postselection.
            scores = measure.binomial(questions[g], cells).sum(axis=1) / shots
        else:
            scores = cells.mean(axis=1)
        rank = np.argsort(-scores, kind='stable')
        angles, velocity = angles[rank], velocity[rank]
        if g+1 in CHECKPOINTS:
            leaders.append(angles[0].copy())
    return np.array(leaders), float(scores[rank[0]])


def evaluate(seed, state, shots, method):
    leaders, feedback = train(seed, state, shots, method)
    # Evaluate the leaders in order. Never choose one using the offline scores.
    curve = win_cells(leaders, state).mean(axis=1)
    return dict(seed=seed, state=state, shots=shots, method=method,
                **dict(zip(LABELS, leaders[-1])), last_feedback=feedback,
                **{f'win{g}': w for g, w in zip(CHECKPOINTS, curve)})


def run(seeds):
    for seed in seeds:
        for arm in ARMS:
            yield evaluate(seed, *arm)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path, help='new CSV file')
    parser.add_argument('--seed', type=int, help='one seed for a quick check')
    args = parser.parse_args()
    with args.output.open('x', newline='') as out:
        writer = None
        for row in run(SEEDS if args.seed is None else [args.seed]):
            if writer is None:
                writer = csv.DictWriter(out, fieldnames=row.keys(), lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)
