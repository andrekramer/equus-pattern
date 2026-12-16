"""A four-beat duet selected by feedback. Run with Python 3 and NumPy.

In the main experiment only the scalar score of a team’s common reply
enters selection. No target frequencies, impulse responses or gradients enter
the population update. All arrays of candidates have a leading team axis.
"""

import argparse
import itertools
import json
from pathlib import Path

import numpy as np


BEATS = 4
SIGNS = np.array(list(itertools.product((-1., 1.), repeat=BEATS)))
# Withhold all eight phrases of odd parity, including their sign reversals.
TRAIN = SIGNS[SIGNS.prod(axis=1) == 1]
TEST = SIGNS[SIGNS.prod(axis=1) == -1]
SIZE, KEEP, GENERATIONS, BATCH = 24, 6, 96, 32
BETA = 0.7
SCALES = np.geomspace(1., 0.001, GENERATIONS - 1)
SEEDS = range(1000, 1064)


def phrases(rng, patterns, n):
    """Each sign pattern equally often, fresh strengths in (0,1]."""
    assert n % len(patterns) == 0
    return np.tile(patterns, (n // len(patterns), 1)) * (1 - rng.random((n, BEATS)))


def layout(kind):
    """Ranges and initial mutation scales in natural units."""
    if kind in ('delay', 'linear'):
        n = BEATS if kind == 'delay' else BEATS ** 2
        return -np.ones(n), np.ones(n), np.full(n, 0.2)
    n = int(kind)
    return (np.repeat([-np.pi, 0.], n), np.repeat([np.pi, 1.], n),
            np.repeat([0.6, 0.2], n))


def listen_rotors(parameters, cues, probe=None):
    """Real input, complex state. No beat number, targets or feedback as inputs."""
    theta, rho = np.split(parameters, 2, axis=1)
    turn = (rho * np.exp(1j * theta))[:, None, :]
    z = np.zeros((len(parameters), len(cues), theta.shape[1]), complex)
    for x in cues.T:
        z = turn * z + x[None, :, None]
    if probe == 'swap':
        # At the bar line, change only which tendency goes with each turn.
        z.imag = np.roll(z.imag, 1, axis=-1)
    elif probe == 'erase':
        z.imag = 0.
    elif probe == 'freeze':
        return np.repeat(z.real.mean(axis=-1, keepdims=True), BEATS, axis=-1)
    elif probe is not None:
        raise ValueError(probe)
    reply = []
    for _ in range(BEATS):
        z = turn * z
        reply.append(z.real.mean(axis=-1))
    return np.stack(reply, axis=-1)


def response(kind, parameters, probe=None):
    """Run the four basis phrases together. For row-vector inputs, reply = x @ M.

    The state of each listener is reset before each phrase. The basis trick
    is exact by linearity and only saves repeated simulations during scoring.
    """
    if kind not in ('linear', 'delay'):
        return listen_rotors(parameters, np.eye(BEATS), probe)
    # Matched four-register comparisons. The delay line shifts on every
    # beat and learns its taps. The recurrent matrix learns all 16 entries.
    state = np.zeros((len(parameters), BEATS, BEATS))
    w = parameters.reshape(-1, BEATS, BEATS) if kind == 'linear' else None
    outputs = []
    for t in range(2 * BEATS):
        if kind == 'linear':
            state = state @ w
            out = state[:, :, 0]
        else:
            out = np.sum(state * parameters[:, None, :], axis=-1)
            state = np.roll(state, 1, axis=-1)
            state[:, :, 0] = 0.
        if t < BEATS:
            state[:, t, 0] += 1.
        else:
            outputs.append(out)
    return np.stack(outputs, axis=-1)


def fitness(y, cues, mode):
    """The partner leaves a gap on each earlier nod. Waiting pays zero."""
    if mode == 'payoff':
        return np.where(y < 0, np.sign(cues), 0.).sum(axis=(1, 2))
    if mode == 'echo':
        return -np.square(y + cues).mean(axis=(1, 2))
    raise ValueError(mode)


def vary(rng, kind, bounds, p, v, scale, method):
    """Retain top teams intact. Their offspring inherit a direction of change."""
    low, high, step = bounds
    parent = np.arange(SIZE - KEEP) % KEEP
    noise = rng.normal(size=v[parent].shape)
    beta = BETA if method in ('inertial', 'solo') else 0.
    v[KEEP:] = beta * v[parent] + np.sqrt(1 - beta ** 2) * noise
    if method == 'random':
        p[KEEP:] = rng.uniform(low, high, size=noise.shape)
        return
    children = p[parent] + scale * step * v[KEEP:]
    if kind not in ('linear', 'delay'):
        turns = children[:, :int(kind)]
        turns[:] = (turns + np.pi) % (2 * np.pi) - np.pi
    p[KEEP:] = np.clip(children, low, high)
    # Replace two offspring by fresh proposals to keep distant alternatives alive.
    p[-2:] = rng.uniform(low, high, size=(2, len(low)))
    v[-2:] = noise[-2:]


def select(p, v, x, kind, mode, method):
    """Rank whole teams unless testing the cost of scoring the members alone."""
    if method == 'solo':
        assert kind == '2'
        # Two parallel searches, with the same number of rotor simulations.
        # Pair the two winners only after each has been ranked on its own.
        solo = p.reshape(SIZE, 2, 2).transpose(0, 2, 1).reshape(-1, 2)
        scores = fitness(x @ response('1', solo), x, mode).reshape(SIZE, 2)
        order = np.argsort(-scores, axis=0, kind='stable')
        order = np.tile(order, (1, 2))  # same permutation for angle and retention
        return np.take_along_axis(p, order, axis=0), np.take_along_axis(v, order, axis=0)
    scores = fitness(x @ response(kind, p), x, mode)
    rank = np.argsort(-scores, kind='stable')  # previously retained teams win ties
    return p[rank], v[rank]


def learn(seed, kind, mode, method):
    # Independent data and search streams. Arms see the same training batches.
    data = np.random.default_rng([seed, 1])
    rng = np.random.default_rng([seed, 2])
    bounds = layout(kind)
    low, high, _ = bounds
    p = rng.uniform(low, high, (SIZE, len(low)))
    v = rng.normal(size=p.shape)
    snapshots = {}
    for g in range(GENERATIONS):
        if g:
            vary(rng, kind, bounds, p, v, SCALES[g - 1], method)
        x = phrases(data, TRAIN, BATCH)
        p, v = select(p, v, x, kind, mode, method)
        if (g + 1) in (1, 8, 24, 48, GENERATIONS):
            snapshots[g + 1] = p[0].copy()
    return snapshots


def metrics(matrix, x):
    y = x @ matrix
    enter, gap = y < 0, x > 0
    binary = SIGNS @ matrix
    return dict(accuracy=float(np.mean(enter == gap)),
                perfect_phrases=float((enter == gap).all(axis=1).mean()),
                misses=int((~enter & gap).sum()), interruptions=int((enter & ~gap).sum()),
                binary_correct=int(((binary < 0) == (SIGNS > 0)).sum()),
                worst_echo=float(np.abs(matrix + np.eye(BEATS)).sum(axis=0).max()))


def evaluate(seed, kind, snapshots):
    x = phrases(np.random.default_rng([seed, 3]), TEST, 2048)
    def read(p, probe=None):
        return response(kind, p[None], probe)[0]
    best = snapshots[GENERATIONS]
    m = read(best)
    row = dict(seed=seed, parameters=best.tolist(), **metrics(m, x))
    row['signal'] = float(-m[0, 0])  # strength of the intended delayed component
    row['choice_pass'] = row['accuracy'] >= 0.99 and row['binary_correct'] == 64
    row['echo_pass'] = row['worst_echo'] <= 0.01
    row['curve'] = {str(g): metrics(read(p), x)['accuracy'] for g, p in snapshots.items()}
    if kind not in ('linear', 'delay'):
        theta, rho = np.split(best, 2)
        # A real input and real readout cannot identify handedness or names.
        order = np.argsort(np.abs(theta))
        row['degrees'] = np.degrees(np.abs(theta[order])).tolist()
        row['retention'] = rho[order].tolist()
        for probe in ('swap', 'erase', 'freeze'):
            row[probe] = metrics(read(best, probe), x)['accuracy']
    return row


ARMS = [
    ('2', 'inertial'), ('2', 'plain'), ('2', 'random'), ('2', 'solo'),
    ('8', 'inertial'), ('8', 'plain'), ('8', 'random'),
    ('1', 'inertial'), ('delay', 'inertial'), ('linear', 'inertial'),
]


def run(seeds):
    for mode in ('payoff', 'echo'):
        for kind, method in ARMS:
            for seed in seeds:
                snapshots = learn(seed, kind, mode, method)
                yield dict(mode=mode, kind=kind, method=method,
                           **evaluate(seed, kind, snapshots))


def summary(rows):
    print('score   team     search      N    first%   mean%   median%   choices   echoes   median max error')
    for mode in ('payoff', 'echo'):
        for kind, method in ARMS:
            arm = [r for r in rows if (r['mode'], r['kind'], r['method']) == (mode, kind, method)]
            first = np.mean([r['curve']['1'] for r in arm])
            acc = [r['accuracy'] for r in arm]
            err = np.median([r['worst_echo'] for r in arm])
            print(f"{mode:7} {kind:8} {method:9} {len(arm):3} {100*first:9.3f} "
                  f"{100*np.mean(acc):8.3f} {100*np.median(acc):9.3f} "
                  f"{sum(r['choice_pass'] for r in arm):8} {sum(r['echo_pass'] for r in arm):8} {err:16.6f}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='save per-seed results to a new JSONL file')
    parser.add_argument('--seed', type=int, help='run one seed instead of the full experiment')
    args = parser.parse_args()
    results = list(run(SEEDS if args.seed is None else [args.seed]))
    summary(results)
    if args.output:
        with args.output.open('x') as out:
            for result in results:
                print(json.dumps(result, separators=(',', ':'), allow_nan=False), file=out)
