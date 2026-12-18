"""Tracking with scalar team scores. Only the referee sees the turning source."""
import argparse
import csv
from itertools import product
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import bell_pair as bell
import experiment as ex


SEEDS = range(50000, 50256)
WARM = ex.GENERATIONS
LEG = 90
STEPS = 2 * LEG
SPEEDS = (0, .25, 1, 2)
FLOORS = {'small': .01, 'middle': 1 / np.sqrt(1000), 'large': .1}
MAIN = (4096, 'middle', 1)
CONDITIONS = list(product(bell.SHOTS, FLOORS, SPEEDS, ('inertial', 'plain')))
CONDITIONS += [(shots, 'middle', 1, 'sign') for shots in bell.SHOTS]


def path(seed, speed):
    """Bob's source rotation in radians. The last step is back at zero."""
    step = np.arange(1, STEPS + 1)
    sign = 1 if seed % 2 == 0 else -1
    return np.deg2rad(sign * speed * np.minimum(step, STEPS-step))


def cells(angles, phi):
    """R_y(phi) on Bob's qubit is R_y(-phi) on his two measurement axes."""
    settings = angles.copy()
    settings[:, 2:] -= phi
    return bell.win_cells(settings, 'bell')


def propose(rng, signs, angles, velocity, scale, method):
    if method != 'sign':
        ex.vary(rng, '4', bell.BOUNDS, angles, velocity, scale, method)
        return
    parents = velocity[:ex.KEEP].copy()
    velocity[:ex.KEEP] *= signs.choice([-1, 1], size=(ex.KEEP, 1))
    ex.vary(rng, '4', bell.BOUNDS, angles, velocity, scale, 'inertial')
    velocity[:ex.KEEP] = parents


def train(seed, shots, floor, method, source, *, variation=propose):
    """Play the whole schedule. Record each incumbent before new selection."""
    search = np.random.default_rng([seed, 2])
    measure = np.random.default_rng([seed, 3])
    signs = np.random.default_rng([seed, 4])
    duration = WARM + len(source)
    if shots:
        questions = np.random.default_rng([seed, 1]).multinomial(
            shots, np.full(4, .25), size=duration)
    angles = search.uniform(*bell.BOUNDS[:2], (ex.SIZE, 4))
    velocity = search.normal(size=angles.shape)
    scales = np.maximum(np.concatenate((ex.SCALES, np.zeros(len(source)))), FLOORS[floor])
    history = np.empty((len(source), 4))
    for g, phi in enumerate(np.concatenate((np.zeros(WARM), source))):
        if g >= WARM:
            history[g-WARM] = angles[0]
        if g:
            variation(search, signs, angles, velocity, scales[g-1], method)
        wins = cells(angles, phi)
        if shots:
            scores = measure.binomial(questions[g], wins).sum(axis=1)
        else:
            scores = wins.mean(axis=1)
        rank = np.argsort(-scores, kind='stable')
        angles, velocity = angles[rank], velocity[rank]
    return history


def diagnostics(angles, source):
    """Offline only. One complex coefficient describes all source orientations."""
    a, b, c, d = np.exp(1j * angles.T)
    z = a.conj()*(c+d) + b.conj()*(c-d)
    if np.any(np.abs(z) < 1e-12):
        raise ValueError('The best fitting angle is undefined for a flat response.')
    phased = z * np.exp(-1j * source)
    diff = -np.rad2deg(np.angle(phased))
    direction = np.sign(np.diff(source, prepend=0.))
    return dict(win=.5 + phased.real/8, fit=.5 + np.abs(z)/8, error=np.abs(diff),
                lag=direction * diff, frozen=.5 + (z[0]*np.exp(-1j * source)).real/8)


def evaluate(seed, shots, floor, speed, method):
    source = path(seed, speed)
    angles = train(seed, shots, floor, method, source)
    metrics = diagnostics(angles, source)
    win = metrics['win']
    return dict(seed=seed, shots=shots, floor=floor, speed=speed, method=method,
                **{k: float(v.mean()) for k, v in metrics.items()},
                first=win[0], outward=win[:LEG].mean(), back=win[LEG:].mean(),
                after_turn=win[LEG:LEG+10].mean())


def run_seed(seed):
    return [evaluate(seed, *condition) for condition in CONDITIONS]


def write(output, seeds, workers):
    with output.open('x', newline='') as out, Pool(workers) as pool:
        writer = None
        for rows in pool.imap(run_seed, seeds):
            if writer is None:
                writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
                writer.writeheader()
            writer.writerows(rows)
            if len(seeds) == 1 or (rows[0]['seed']+1) % 16 == 0:
                print('Completed seed', rows[0]['seed'], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path, help='new CSV file')
    parser.add_argument('--seed', type=int, help='only run this seed')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    write(args.output, SEEDS if args.seed is None else [args.seed], args.workers)
