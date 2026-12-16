"""Frozen-rule evaluation. Scores and old winners are observable only offline."""
import argparse
from pathlib import Path

import numpy as np

import experiment as ex
import switch as sw
import retention as rt


SEEDS = range(20000, 20096)
CALIBRATE = range(16000, 16012)


def schedule(seed, case):
    if case == 'varied':
        order = 'ABABA' if seed % 2 == 0 else 'BABAB'
        sizes = np.random.default_rng([seed, 9]).integers(51, 126, size=5)
    else:
        order, sizes = case, [sw.LENGTH]*3
    return list(zip(order, sizes))


def calibrate(rules):
    """Estimate recall frequency conditional on availability on separate lives."""
    count, chances = np.zeros(len(rules)), np.zeros(len(rules))
    for seed in CALIBRATE:
        available = np.zeros(len(rules), bool)
        for pop, _, woke in rt.walk(seed, rules, 'A'*96+'B'*96+'A'*96):
            count += woke
            chances += available
            available = pop.idle.any(axis=1)
    return count / np.maximum(chances, 1)


def experiment(seed, case, fits, rates):
    """Play a full history, then inspect the selected leaders in each block."""
    controls = ['learned']
    if case == 'ABA':
        controls += ['random_keep', 'random_time', 'initial']
    arms = [(method, fit) for method in controls for fit in fits]
    names = [(method, fit['seed']) for method, fit in arms] + [('ordinary', 0), ('archive', 0)]
    rules = [f['initial'] if m == 'initial' else f['rule'] for m, f in arms]
    rules.append(np.zeros(rt.DIM))
    pop = rt.Teams(seed, rules, [m for m, _ in names[:-1]], np.r_[np.tile(rates, len(controls)), 0.])
    archive = sw.Population(seed, '4', 'archive', 'inertial')
    data = np.random.default_rng([seed, 1])
    held = ex.phrases(np.random.default_rng([seed, 3]), ex.TEST, sw.TEST_SIZE)
    seen = {'A': [], 'B': []}
    n = len(names)
    previous = None
    for phase, (order, size) in enumerate(schedule(seed, case), 1):
        leaders = np.empty((size, n, rt.PARAMS))
        inactive = np.zeros((size, n), int)
        recalled = np.zeros((size, n), bool)
        target = held[:, sw.ORDERS[order]] > 0
        for g in range(size):
            x = ex.phrases(data, ex.TRAIN, ex.BATCH)
            reward = sw.partner(x, order)
            inactive[g, :-1] = pop.idle.sum(axis=1)
            # The archive baseline can test two saved teams each batch.
            _, recalled[g, :-1] = pop.play(x, reward)
            leaders[g, :-1] = pop.p[:, 0]
            leaders[g, -1] = archive.play(x, reward)
        # Nothing in the evaluation below flows back to either population.
        for j, (method, fit) in enumerate(names):
            p = leaders[:, j]
            if previous is not None:
                start = held @ ex.response('4', previous[j:j+1])[0]
                before = np.sum((start < 0) == target)
            else:
                before = None
            selected = np.vstack((p[:sw.EARLY], p[-1]))
            counted = np.count_nonzero((held @ ex.response('4', selected) < 0) == target,
                                       axis=(1, 2))
            # Include only leaders of previous blocks in this same arrangement.
            exact = any(np.any(np.all(block[:, j] == p[0], axis=1)) for block in seen[order])
            yield dict(seed=seed, case=case, phase=phase, order=order, length=size,
                       method=method, fit=fit, before=before, first=counted[0],
                       eighth=counted[7], early=counted[:-1].sum(), final=counted[-1],
                       exact=int(exact), wake=int(recalled[0, j]) if fit else None,
                       later_wakes=recalled[1:, j].sum() if fit else None,
                       inactive=inactive[:, j].sum(), max_idle=inactive[:, j].max(),
                       first_idle=inactive[0, j], available=np.sum(inactive[:, j] > 0))
        previous = leaders[-1]
        seen[order].append(leaders)


def run(seeds):
    fits = rt.read_rules()
    rates = calibrate(np.array([f['rule'] for f in fits]))
    print('Random timing probabilities:', rates, flush=True)
    for seed in seeds:
        for case in ('ABA', 'BBA', 'varied'):
            yield from experiment(seed, case, fits, rates)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=int)
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f'{args.output} already exists')
    records = list(run(SEEDS if args.seed is None else [args.seed]))
    sw.write(args.output, records)
    print('Wrote', len(records), 'blocks')
