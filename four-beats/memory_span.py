"""Select a history by predicting the next Four Beats practice bill."""
import argparse
from collections import deque
from pathlib import Path
from typing import NamedTuple

import numpy as np

import audit_readiness as ar
import readiness as rd
import retention as rt


RANGES = {'main': range(630000, 630672), 'repeat': range(640000, 640672)}
ARCHIVE = Path(__file__).with_name('memory-span.csv')
LENGTHS = (None, 144, 48, 16)  # Longest first for ties.
SCORE_PERIOD = 48
CASES = ('LLL', 'HHH', 'LHH', 'HLL', 'LHL', 'HLH')
REPLAYS = 384


class Listener:
    """All histories predict the same chosen action from its past bills only."""

    def __init__(self, shape):
        self.histories = [ar.Memory(shape, length) for length in LENGTHS]
        self.score = np.zeros((len(LENGTHS), *shape))
        self.losses = deque()

    def select(self):
        # Ignore round-off from subtracting expired squared errors.
        return (self.score <= self.score.min(axis=0) + 1e-6).argmax(axis=0)

    def choose(self, index, coin):
        options = np.stack([h.choose(coin) for h in self.histories])
        return np.take_along_axis(options, index[None], axis=0)[0]

    def predict(self, allow):
        guesses = []
        for history in self.histories:
            count = np.where(allow, history.count[1], history.count[0])
            total = np.where(allow, history.total[1], history.total[0])
            # Back off to the mean of both actions when the chosen one is absent.
            numerator = np.where(count, total, history.total.sum(axis=0))
            denominator = np.where(count, count, history.count.sum(axis=0))
            guesses.append(numerator / np.maximum(denominator, 1))
        return np.stack(guesses)

    def observe(self, allow, prediction, bill):
        loss = (bill - prediction)**2
        if len(self.losses) == SCORE_PERIOD:
            self.score -= self.losses.popleft()
        self.score += loss
        self.losses.append(loss)
        for history in self.histories:
            history.observe(allow, bill)
        return loss


class Draws(NamedTuple):
    order: np.ndarray
    future: np.ndarray
    action: np.ndarray
    first: np.ndarray
    second: np.ndarray

    def lasting(self, case):
        """Only the experimenter calls this. Boundaries count completed choices."""
        rates = np.array([.05 if c == 'L' else .65 for c in case])
        t = np.arange(len(self.order))[:, None]
        return (self.future < np.where(t < self.first, rates[0],
                                      np.where(t < self.second, rates[1], rates[2]))).astype(int)


def draws(schedule, n=REPLAYS, *, ranges=RANGES):
    sample = ranges[schedule]

    def rng(stream):
        return np.random.default_rng([sample.start, 51, stream])

    shape = (len(sample), n)
    order = rng(1).permuted(np.broadcast_to(np.arange(len(sample))[:, None], shape), axis=0)
    return Draws(order, rng(2).random(shape), rng(3).random((*shape, len(rt.FITS))),
                 rng(4).integers(192, 257, n), rng(5).integers(416, 481, n))


class Result(NamedTuple):
    lengths: np.ndarray    # Indices in LENGTHS, by time, replay and fit.
    allow: np.ndarray
    costs: dict            # Test errors per 100 beats, by policy, replay and fit.
    mse: np.ndarray        # Same-action forecast losses, adaptive then fixed.


def replay(data, world, case):
    """One adaptive listener and four independent fixed-length listeners."""
    shape = world.action.shape[1:]
    agent = Listener(shape)
    fixed = {str(w or 'all'): ar.Memory(shape, w) for w in LENGTHS}
    errors = {k: np.zeros(shape, dtype=np.int64) for k in ('adaptive', *fixed)}
    loss = np.zeros((1+len(LENGTHS), *shape))
    lengths = np.empty(world.action.shape, dtype=np.uint8)
    allow = np.empty(world.action.shape, dtype=bool)
    future = world.lasting(case)
    for t, indices in enumerate(world.order):
        coin = world.action[t]
        lengths[t] = agent.select()
        allow[t] = agent.choose(lengths[t], coin)
        prediction = agent.predict(allow[t])
        actions = {name: h.choose(coin) for name, h in fixed.items()}

        hold, ordinary = np.moveaxis(data[indices, :, :, future[t]], 2, 0)
        bill = np.where(allow[t], ordinary[..., 0], hold[..., 0])
        errors['adaptive'] += np.where(allow[t], ordinary[..., 2], hold[..., 2])
        losses = agent.observe(allow[t], prediction, bill)
        loss[0] += np.take_along_axis(losses, lengths[t, None], axis=0)[0]
        loss[1:] += losses
        for name, act in actions.items():
            fixed[name].observe(act, np.where(act, ordinary[..., 0], hold[..., 0]))
            errors[name] += np.where(act, ordinary[..., 2], hold[..., 2])
    n = len(world.order)
    return Result(lengths, allow, {k: v * (100 / (n*rd.TEST)) for k, v in errors.items()},
                  loss / n * (100/rd.PRACTICE)**2)


def exchange(traces):
    """Preserve the full collection of length paths, changing who receives each."""
    out = np.empty_like(traces)
    cases, _, n, _ = traces.shape
    assert n % cases == 0
    for r in range(n):
        out[:, :, r] = np.roll(traces[:, :, (r+1) % n], -(r % cases), axis=0)
    return out


def exchanged_cost(data, world, case, lengths):
    """The donor supplies only the length. Each recipient has its own bills."""
    agent = Listener(world.action.shape[1:])
    errors = np.zeros(world.action.shape[1:], dtype=np.int64)
    future = world.lasting(case)
    for t, indices in enumerate(world.order):
        act = agent.choose(lengths[t], world.action[t])
        hold, ordinary = np.moveaxis(data[indices, :, :, future[t]], 2, 0)
        bill = np.where(act, ordinary[..., 0], hold[..., 0])
        for h in agent.histories:
            h.observe(act, bill)
        errors += np.where(act, ordinary[..., 2], hold[..., 2])
    return errors * (100 / (len(world.order)*rd.TEST))


def compare(data, world):
    results = {case: replay(data, world, case) for case in CASES}
    donors = exchange(np.stack([r.lengths for r in results.values()]))
    for case, lengths in zip(CASES, donors):
        results[case].costs['exchanged'] = exchanged_cost(data, world, case, lengths)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate the fresh paired histories.')
    parser.add_argument('--output', type=Path, required=True, help='new CSV path')
    rd.generate(parser.parse_args().output, ranges=RANGES)
