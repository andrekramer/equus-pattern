"""Judge Four Beats histories by the choices they recommend on one-bill feedback."""
import argparse
from collections import deque
from pathlib import Path
from typing import NamedTuple

import numpy as np

import memory_span as ms
import readiness as rd
import retention as rt


RANGES = {'main': range(650000, 650672), 'repeat': range(660000, 660672)}
ARCHIVE = Path(__file__).with_name('decision-credit.csv')
LEARNERS = 96
CHECKPOINTS = (1, 6, 24, 96)
LABELS = tuple(str(n or 'all') for n in ms.LENGTHS)


def credit(q, p, allow, bill, baseline):
    """Estimate each adviser's excess cost over the listener's own randomisation.

    An action with low sampling probability receives proportionally more weight.
    If the action is forced, all advisers agree and the contribution is zero.
    """
    signed = np.where(allow, p, -(1-p))
    return (q-p) * ((bill-baseline)/signed)


def winner(scores):
    # Prioritise the longer history in a numerical tie.
    return (scores <= scores.min(axis=0)+1e-6).argmax(axis=0)


class Ballot(NamedTuple):
    advice: np.ndarray
    probability: np.ndarray
    allow: np.ndarray
    forecasts: np.ndarray


class Judge:
    """One choice and one practice bill per listener. No access to the fork."""

    def __init__(self, shape, mode):
        self.mode = mode
        self.agent = ms.Listener(shape)
        self.recent = np.zeros_like(self.agent.score)
        self.buffer = deque()
        self.n = 0

    def vote(self, coin):
        q = np.stack([h.probability() for h in self.agent.histories])
        if self.mode == 'practice':
            p = q.mean(axis=0)
        else:
            if self.mode == 'decision':
                index = winner(self.recent)
            elif self.mode == 'forecast':
                index = self.agent.select()
            else:
                raise ValueError(self.mode)
            p = np.take_along_axis(q, index[None], axis=0)[0]
            # Keep both alternatives observable on disagreements, even if this
            # particular history is missing an action and would force a trial.
            p = np.where(np.ptp(q, axis=0) > 0, np.clip(p, .1, .9), p)
        allow = coin < p
        return Ballot(q, p, allow, self.agent.predict(allow))

    def observe(self, vote, bill):
        baseline = self.agent.histories[0].total.sum(axis=0) / max(1, self.n)
        delta = credit(vote.advice, vote.probability, vote.allow, bill, baseline)
        if self.mode == 'decision':
            if len(self.buffer) == ms.SCORE_PERIOD:
                self.recent -= self.buffer.popleft()
            self.buffer.append(delta)
            self.recent += delta
        loss = self.agent.observe(vote.allow, vote.forecasts, bill)
        self.n += 1
        return delta, loss


class Life(NamedTuple):
    # First four fields are indexed by adviser, listener and fit.
    decision: np.ndarray
    forecast: np.ndarray
    practice_check: np.ndarray
    test_check: np.ndarray
    disagreement: np.ndarray
    paid: np.ndarray
    actions: np.ndarray


def play(data, order, future, coins, mode):
    """Audit the unseen costs only after the action and one-bill update."""
    shape = coins.shape[1:]
    judge = Judge(shape, mode)
    totals = np.zeros((4, len(LABELS), *shape))
    decision, forecast, practice_check, test_check = totals
    disagreement = np.empty(coins.shape, dtype=bool)
    paid = np.zeros(shape)
    actions = np.empty(coins.shape, dtype=bool)
    for t, row in enumerate(order):
        vote = judge.vote(coins[t])
        actions[t] = vote.allow
        hold, allow = np.moveaxis(data[row, :, :, future[t]], 2, 0)
        bill = np.where(vote.allow, allow[..., 0], hold[..., 0])
        delta, loss = judge.observe(vote, bill)
        decision += delta
        forecast += loss
        # Same past, same future, change just this decision. These observer
        # measurements never enter the judge or the choice of winning length.
        relative = vote.advice - vote.probability
        practice_check += relative * (allow[..., 0] - hold[..., 0])
        test_check += relative * (allow[..., 2] - hold[..., 2])
        disagreement[t] = vote.advice[1] != vote.advice[2]
        paid += np.where(vote.allow, allow[..., 2], hold[..., 2])
    n = len(order)
    return Life(decision * (100/(n*rd.PRACTICE)), forecast * ((100/rd.PRACTICE)**2/n),
                practice_check * (100/(n*rd.PRACTICE)), test_check * (100/(n*rd.TEST)),
                disagreement, paid * (100/(n*rd.TEST)), actions)


def practice_draws(schedule, round_index, n):
    """Six fresh lives per listener. Only the experimenter knows the cases."""
    rng = np.random.default_rng([ms.RANGES[schedule].start, 83, round_index])
    cases = rng.permuted(np.tile(np.arange(len(ms.CASES))[:, None], (1, n)), axis=0)
    size = len(ms.RANGES[schedule])
    shape = size, cases.size
    order = rng.permuted(np.broadcast_to(np.arange(size)[:, None], shape), axis=0)
    t = np.arange(size)[:, None]
    first = rng.integers(192, 257, cases.size)
    second = rng.integers(416, 481, cases.size)
    phase = (t >= first).astype(int) + (t >= second)
    rates = np.array([[.05 if c == 'L' else .65 for c in case] for case in ms.CASES])
    future = (rng.random(shape) < rates[cases.ravel(), phase]).astype(int)
    coins = rng.random((*shape, len(rt.FITS)))
    return cases, order, future, coins


def practice(data, schedule, n=LEARNERS, rounds=16):
    """Return scores for each life. No history of actions crosses a lifetime."""
    records, labels, disagreement = [], [], []
    for j in range(rounds):
        cases, order, future, coins = practice_draws(schedule, j, n)
        result = play(data, order, future, coins, 'practice')
        # life, metric, adviser, independent learner, fit
        scores = np.stack(result[:4]).reshape(4, len(LABELS), len(ms.CASES), n, -1)
        records.append(np.moveaxis(scores, 2, 0))
        labels.append(cases)
        disagreement.append(result.disagreement.mean(axis=0).reshape(len(ms.CASES), n, -1))
    return np.concatenate(records), np.concatenate(labels), np.concatenate(disagreement)


def test_costs(data, schedule, n=ms.REPLAYS):
    """Each controller starts anew and receives only its own chosen bills."""
    world = ms.draws(schedule, n, ranges=RANGES)
    fixed, live, windows = [], [], []
    for case in ms.CASES:
        future = world.lasting(case)
        # The original fixed controllers keep the original forced exploration.
        costs = ms.replay(data, world, case).costs
        fixed.append(np.stack([costs[name] for name in LABELS]))
        online = [play(data, world.order, future, world.action, mode)
                  for mode in ('decision', 'forecast')]
        live.append(np.stack([run.paid for run in online]))
        # Count differences in the previous 48 bills, excluding the first
        # 96 choices so neither history is identical by construction.
        windows.append([window_counts(run.disagreement) for run in online])
    return np.stack(fixed), np.stack(live), np.array(windows)


def window_counts(disagreement):
    prefix = np.cumsum(disagreement, axis=0, dtype=np.int32)
    span = ms.SCORE_PERIOD
    counts = prefix[2*span-1:-1] - prefix[span-1:-1-span]
    return np.bincount(counts.ravel(), minlength=span+1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate the independent test archive.')
    parser.add_argument('--output', type=Path, required=True, help='new CSV path')
    rd.generate(parser.parse_args().output, ranges=RANGES)
