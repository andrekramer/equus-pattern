"""Play continuously through two unannounced changes in the partner's order.

Run from the repository root with python3 four-beats/switch.py --output scores.csv.
Only the partner knows the order. Selection receives one payoff per team.
"""
import argparse
import csv
from pathlib import Path

import numpy as np

import experiment as ex


LENGTH = ex.GENERATIONS
SEEDS = range(2000, 2064)
TEST_SIZE = 2048
BEAT_COUNT = TEST_SIZE * ex.BEATS
EARLY = 24
ORDERS = {'A': [0, 1, 2, 3], 'B': [2, 3, 0, 1]}
ARMS = [(kind, schedule, method)
        for kind, schedule in [('2', 'cool'), ('4', 'cool'), ('2', 'mixed'),
                               ('4', 'mixed'), ('4', 'archive'), ('delay6', 'mixed')]
        for method in ('inertial', 'plain')]


def bounds_for(kind):
    if kind == 'delay6':
        return -np.ones(6), np.ones(6), np.full(6, .2)
    return ex.layout(kind)


def response(kind, teams):
    if kind == 'delay6':
        # y(t) is the weighted sum of x(t-1), ..., x(t-6).
        i = np.arange(ex.BEATS)
        lag = ex.BEATS + i[None, :] - i[:, None]
        return np.pad(teams, ((0, 0), (1, 1)))[:, lag]
    return ex.response(kind, teams)


def partner(cues, order):
    target = cues[:, ORDERS[order]]

    def reward(replies):
        return ex.fitness(replies, target, 'payoff')

    return reward


class Population:
    """One uninterrupted search. No phase, order or change signal is supplied."""

    def __init__(self, seed, kind, schedule, method):
        self.kind, self.schedule, self.method = kind, schedule, method
        self.bounds = bounds_for(kind)
        self.rng = np.random.default_rng([seed, 2])
        self.scales = np.random.default_rng([seed, 4])
        self.memory = np.random.default_rng([seed, 5])
        low, high, _ = self.bounds
        self.p = self.rng.uniform(low, high, (ex.SIZE, len(low)))
        self.v = self.rng.normal(size=self.p.shape)
        self.saved = []
        self.age = 0

    def propose(self):
        if self.schedule == 'cool':
            scale = ex.SCALES[min(self.age - 1, len(ex.SCALES) - 1)]
        else:
            scale = 10. ** self.scales.uniform(-3., 0., (ex.SIZE - ex.KEEP, 1))
        domain = 'delay' if self.kind == 'delay6' else self.kind
        ex.vary(self.rng, domain, self.bounds, self.p, self.v, scale, self.method)
        if self.saved:
            # Reuse two of the 16 offspring slots. Keep the two immigrants.
            n = len(self.saved)
            for slot, idx in zip((-4, -3), self.memory.choice(n, 2, replace=n < 2)):
                self.p[slot], self.v[slot] = self.saved[idx]

    def play(self, cues, reward):
        if self.age:
            self.propose()
        scores = reward(cues @ response(self.kind, self.p))
        rank = np.argsort(-scores, kind='stable')
        self.p, self.v = self.p[rank], self.v[rank]
        self.age += 1
        if self.schedule == 'archive':
            # Reservoir sample of earlier winners, without labels or old scores.
            idx = self.memory.integers(self.age) if self.age > ex.KEEP else len(self.saved)
            if idx < ex.KEEP:
                snapshot = (self.p[0].copy(), self.v[0].copy())
                if idx == len(self.saved):
                    self.saved.append(snapshot)
                else:
                    self.saved[idx] = snapshot
        return self.p[0].copy()


def train(seed, kind, schedule, method, history):
    """Save leaders and pools for offline inspection. Only the partner changes."""
    data = np.random.default_rng([seed, 1])
    pop = Population(seed, kind, schedule, method)
    episodes = []
    previous = None
    for phase, order in enumerate(history):
        leaders = []
        for _ in range(LENGTH):
            x = ex.phrases(data, ex.TRAIN, ex.BATCH)
            if order != '-':  # Fresh-start control skips the first two blocks' cues.
                leaders.append(pop.play(x, partner(x, order)))
        if order == '-':
            continue
        survivors = pop.p[:ex.KEEP].copy()
        saved = [p for p, _ in pop.saved]
        episodes.append((phase + 1, order, previous, np.array(leaders), survivors, saved))
        previous = leaders[-1]
    return episodes


def first_sustained(counts):
    """First of three consecutive >=90% scores. LENGTH+1 marks no such run."""
    good = 10 * counts >= 9 * BEAT_COUNT
    hits = np.flatnonzero(good[:-2] & good[1:-1] & good[2:])
    return int(hits[0] + 1) if hits.size else LENGTH + 1


def evaluate(seed, kind, schedule, method, history, episodes):
    x = ex.phrases(np.random.default_rng([seed, 3]), ex.TEST, TEST_SIZE)
    for phase, order, previous, leaders, survivors, saved in episodes:
        target = x[:, ORDERS[order]] > 0
        mats = response(kind, leaders)
        # Each row below is a frozen team. No probe ever affects selection.
        count = np.count_nonzero((x @ mats < 0) == target, axis=(1, 2))
        enter = x @ mats[-1] < 0
        binary = np.array_equal(ex.SIGNS @ mats[-1] < 0, ex.SIGNS[:, ORDERS[order]] > 0)
        start = None
        if previous is not None:
            before = x @ response(kind, previous[None])[0] < 0
            start = np.count_nonzero(before == target)

        def best_a(pool):
            if not len(pool):
                return None
            choices = x @ response(kind, np.asarray(pool)) < 0
            return np.count_nonzero(choices == (x > 0), axis=(1, 2)).max()

        yield dict(seed=seed, kind=kind, schedule=schedule, method=method,
                   history=history, phase=phase, order=order, before=start,
                   g1=count[0], g8=count[7], g24=count[23], g48=count[47], g96=count[-1],
                   first24=count[:EARLY].sum(), total=count.sum(),
                   sustained90=first_sustained(count),
                   passed=int(100*count[-1] >= 99*BEAT_COUNT and binary),
                   missed=np.count_nonzero(~enter & target),
                   interrupted=np.count_nonzero(enter & ~target),
                   best_six_A=best_a(survivors), best_saved_A=best_a(saved),
                   parameters=' '.join(map(str, leaders[-1].tolist())))


def conditions():
    for kind, schedule, method in ARMS:
        for history in ('ABA', 'BBA'):
            yield kind, schedule, method, history
        if kind == '4' and schedule in ('mixed', 'archive'):
            yield kind, schedule, method, '--A'


def run(seeds):
    for condition in conditions():
        for seed in seeds:
            episodes = train(seed, *condition)
            yield from evaluate(seed, *condition, episodes)


def write(path, rows):
    with path.open('x', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='create a new CSV')
    parser.add_argument('--seed', type=int, help='run a single seed')
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f'{args.output} already exists')
    results = list(run(SEEDS if args.seed is None else [args.seed]))
    write(args.output, results)
    print(f'Wrote {len(results)} blocks to {args.output}')
