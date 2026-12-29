"""Paired break-even estimates and blind online replays of the recorded forks."""
import argparse
from collections import deque
import csv
from pathlib import Path

import numpy as np

import readiness as rd
import retention as rt
import switch as sw


PRICES = ((1, 1), (2, 1), (1, 2))  # brief, lasting
STEADY = (.05, .10, .20, .25, .30, .40, .50, .65)
CHANGES = ((.05, .65, .05), (.65, .05, .65))
BLOCK, REPLAYS = 128, 512
MEMORIES = {'all': None, 'recent': 48}


def load(path=rd.ARCHIVE, *, ranges=None):
    """Per schedule, axes are history, fit, choice, future, measurement."""
    if ranges is None:
        ranges = {name: rd.seeds(name) for name in rd.START}
    banks = {}
    with path.open(newline='') as f:
        rows = csv.reader(f)
        assert tuple(next(rows)) == rd.FIELDS
        for schedule, sample in ranges.items():
            data = np.empty((len(sample), len(rt.FITS), 2, 2, 3), dtype=np.int64)
            for i, seed in enumerate(sample):
                for m, method in enumerate(rd.METHODS):
                    for k, future in enumerate(rd.FUTURES):
                        for j, fit in enumerate(rt.FITS):
                            row = next(rows)
                            assert row[:5] == [schedule, str(seed), str(fit), method, future]
                            data[i, j, m, k] = list(map(int, row[5:]))
            practice, first, total = np.moveaxis(data, -1, 0)
            assert np.all((0 <= practice) & (practice <= rd.PRACTICE))
            assert np.all((0 <= first) & (first <= sw.BEAT_COUNT))
            assert np.all((0 <= total - first) & (total - first <= rd.TEST - sw.BEAT_COUNT))
            # One leader must answer both orders on the first test.
            assert np.all(abs(first.sum(-1) - sw.BEAT_COUNT) <= sw.BEAT_COUNT // 2)
            assert np.all(abs(first[..., 1] - first[..., 0]) <= sw.BEAT_COUNT // 2)
            banks[schedule] = data
        assert next(rows, None) is None
    return banks


def saving(effects, p, prices=(1, 1)):
    """Effects are hold errors minus ordinary errors, brief then lasting."""
    return (1-p)*prices[0]*effects[..., 0] + p*prices[1]*effects[..., 1]


def crossing(effects, prices=(1, 1)):
    loss = -prices[0]*effects[..., 0]
    gain = prices[1]*effects[..., 1]
    if np.any(loss <= 0) or np.any(gain <= 0):
        raise ValueError('No interior crossing with ordinary selection favoured at high p')
    return loss / (loss + gain)


def interval(values):
    low, high = np.percentile(values[1:], [2.5, 97.5])
    return f'{values[0]:.3f} [{low:.3f}, {high:.3f}]'


def paired(data, rng_seed):
    # Resample paired histories, preserving the same draws across all contrasts.
    rng = np.random.default_rng(rng_seed)
    per_fit = (data[:, :, 0] - data[:, :, 1]) * (100 / np.array(
        [rd.PRACTICE, sw.BEAT_COUNT, rd.TEST]))
    histories = per_fit.mean(axis=1)
    draws = [histories.mean(axis=0, keepdims=True)]
    for _ in range(100):
        sample = rng.integers(len(histories), size=(200, len(histories)))
        draws.append(histories[sample].mean(axis=1))
    practice, first, full = np.moveaxis(np.concatenate(draws), -1, 0)
    print('Hold minus ordinary errors per 100 beats, brief then lasting')
    for name, a in [('practice', practice), ('first', first), ('24 panels', full)]:
        print(name, interval(a[:, 0]), interval(a[:, 1]), 'crossing %', interval(100*crossing(a)))
    fits = per_fit.mean(axis=0)[..., 2]
    print('24-panel effects by fit', rt.FITS, '\n', fits, '\ncrossings %', 100*crossing(fits))
    for prices in PRICES:
        print('Prices', prices, 'crossing %', interval(100*crossing(full, prices)),
              'saving at 25%', interval(saving(full, .25, prices)))
    for p in STEADY:
        print(f'p = {p:.0%}', interval(saving(full, p)))


class Memory:
    """Independent two-action learners, vectorised over replays and fits."""

    def __init__(self, shape, window):
        self.window = window
        self.recent = deque()
        self.count = np.zeros((2, *shape), dtype=np.int64)
        self.total = np.zeros_like(self.count)

    def probability(self):
        hold, allow = self.count
        # Compare mean bills by cross multiplication. Integer ties are exact.
        diff = self.total[0]*allow - self.total[1]*hold
        chance = .5 + .4*np.sign(diff)
        chance = np.where((hold == 0) & (allow > 0), 0., chance)
        chance = np.where((allow == 0) & (hold > 0), 1., chance)
        return chance

    def choose(self, coin):
        return coin < self.probability()

    def observe(self, allow, bill):
        if self.window and len(self.recent) == self.window:
            old, cost = self.recent.popleft()
            self.count -= old
            self.total -= old * cost
        chosen = np.stack((~allow, allow))
        self.count += chosen
        self.total += chosen * bill
        if self.window:
            self.recent.append((chosen, bill))


def draws(schedule):
    """Each column visits each history once. The future is independent of the order."""
    def rng(stream):
        return np.random.default_rng([rd.START[schedule], 27, stream])

    shape = rd.SIZE, REPLAYS
    order = rng(1).permuted(np.broadcast_to(np.arange(rd.SIZE)[:, None], shape), axis=0)
    return order, rng(2).random(shape), rng(3).random((*shape, len(rt.FITS)))


def replay(data, randoms, rates, prices=(1, 1)):
    """Pick one action before revealing its practice bill. Test scores only audit it."""
    order, future_coin, action_coin = randoms
    rates = np.repeat(rates, BLOCK)
    assert len(rates) == len(order)
    policies = {name: Memory(action_coin.shape[1:], window) for name, window in MEMORIES.items()}
    choices = {name: np.empty_like(action_coin, dtype=bool) for name in policies}
    costs = {name: np.zeros(action_coin.shape[1:], dtype=np.int64)
             for name in ('hold', 'ordinary', *policies)}
    prices = np.asarray(prices)
    lasting = future_coin < rates[:, None]
    for t, indices in enumerate(order):
        for name, policy in policies.items():
            choices[name][t] = policy.choose(action_coin[t])
        future = lasting[t].astype(int)
        records = data[indices, :, :, future]
        price = prices[future, None]
        hold, ordinary = records[:, :, 0], records[:, :, 1]
        costs['hold'] += price * hold[..., 2]
        costs['ordinary'] += price * ordinary[..., 2]
        for name, policy in policies.items():
            allow = choices[name][t]
            bill = price * np.where(allow, ordinary[..., 0], hold[..., 0])
            policy.observe(allow, bill)
            costs[name] += price * np.where(allow, ordinary[..., 2], hold[..., 2])
    # Retain per-replay and per-fit costs, including exploration from the first choice.
    return choices, {k: v * (100 / (len(order)*rd.TEST)) for k, v in costs.items()}, lasting.mean()


def block_savings(data, randoms, rates, choices):
    """Descriptive split of the equal-price saving relative to always allowing."""
    order, coin, _ = randoms
    future = (coin < np.repeat(rates, BLOCK)[:, None]).astype(int)
    excess = data[:, :, 1, :, 2] - data[:, :, 0, :, 2]
    saved = np.where(choices, 0, excess[order, :, future])
    return saved.reshape(len(rates), BLOCK, -1).mean(axis=(1, 2)) * (100 / rd.TEST)


def report(data, randoms):
    print('Target, realised %, prices, last 128 ordinary % (all, recent), '
          'full cost per 100 (hold, ordinary, all, recent)')
    settings = [(p, PRICES[0]) for p in STEADY] + [(.25, prices) for prices in PRICES[1:]]
    for p, prices in settings:
        choices, costs, actual = replay(data, randoms, (p,)*3, prices)
        ready = [round(float(100*a[-BLOCK:].mean()), 2) for a in choices.values()]
        print(f'{p:.0%} {actual:.3%}', prices, ready, *(f'{c.mean():.4f}' for c in costs.values()))
    for rates in CHANGES:
        choices, costs, actual = replay(data, randoms, rates)
        print(rates, f'realised {actual:.3%}', 'full costs',
              {k: round(float(c.mean()), 4) for k, c in costs.items()})
        for name, a in choices.items():
            blocks = a.reshape(3, BLOCK, -1)
            print(name, 'first and last 32 per block (%)',
                  np.round(100*np.stack([blocks[:, :32].mean((1, 2)),
                                         blocks[:, -32:].mean((1, 2))], axis=1), 2))
        saved = block_savings(data, randoms, rates, choices['recent'])
        np.testing.assert_allclose(saved.mean(), (costs['ordinary'] - costs['recent']).mean())
        print('Recent saving vs ordinary by block', saved.round(4))
        for name in ('hold', 'ordinary', 'all'):
            delta = costs[name] - costs['recent']
            print(f'recent saving vs {name} {delta.mean():+.4f}, '
                  f'fraction ahead {np.mean(delta > 0):.1%}, by fit', delta.mean(axis=0).round(4))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=rd.ARCHIVE)
    for i, (schedule, data) in enumerate(load(parser.parse_args().input).items()):
        print(schedule, rd.SIZE, 'paired histories')
        paired(data, 1123 + i)
        report(data, draws(schedule))
