"""Two players, two private VSR searches. No external sequence or joint score."""
import argparse
import csv
from collections import deque
from itertools import product
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import experiment as ex


SEEDS = range(60000, 60512)
NOTES, WINDOW, BEATS = 4, 32, 192
METHODS = ('inertial', 'plain', 'random', 'fixed', 'count', 'separate')
ARMS = list(product((False, True), METHODS))
KEYS = np.arange(NOTES)
BOUNDS = {n: tuple(np.full(n, v) for v in (-np.pi, np.pi, .3))
          for n in (NOTES, 2*NOTES)}


def decode(p):
    """One of four notes for each input. Handle a wrapped endpoint as zero."""
    return np.floor((p + np.pi)*(NOTES/(2*np.pi))).astype(int) % NOTES


class Listener:
    def __init__(self, seed, side, method, explore):
        self.method = method
        self.rng = np.random.default_rng([seed, side, 1])
        self.opening = int(np.random.default_rng([seed, side, 2]).integers(NOTES))
        self.probes = (np.random.default_rng([seed, side, 3]).random(BEATS) < .125) & explore
        self.trials = np.random.default_rng([seed, side, 4]).integers(NOTES, size=BEATS)
        self.history = deque()
        self.counts = np.zeros((NOTES, NOTES), dtype=int)
        self.p = self.rng.uniform(-np.pi, np.pi, (ex.SIZE, NOTES))
        if method == 'separate':
            playing = self.rng.uniform(-np.pi, np.pi, (ex.SIZE, NOTES))
            self.p = np.concatenate((self.p, playing), axis=1)
        self.v = self.rng.normal(size=self.p.shape)
        self.tables = decode(self.p)

    def leader(self):
        # First block predicts, last block plays. They coincide unless separated.
        return self.tables[0, :NOTES].copy(), self.tables[0, -NOTES:].copy()

    def decide(self, own, heard, t):
        prediction = self.tables[0, own]
        if self.probes[t] and self.method in ('fixed', 'count'):
            return prediction, self.trials[t]
        row = -1 if self.probes[t] else 0
        return prediction, self.tables[row, -NOTES+heard]

    def observe(self, own, answer):
        """Only my previous note and the partner's new reply enter selection."""
        if self.method == 'fixed':
            return
        if len(self.history) == WINDOW:
            self.counts[self.history.popleft()] -= 1
        self.history.append((own, answer))
        self.counts[own, answer] += 1
        if self.method == 'count':
            best = self.counts.argmax(axis=1)
            change = self.counts[KEYS, best] > self.counts[KEYS, self.tables[0]]
            self.tables[0, change] = best[change]
            return
        scores = self.counts[KEYS, self.tables[:, :NOTES]].sum(axis=1)
        order = np.argsort(-scores, kind='stable')
        self.p, self.v = self.p[order], self.v[order]
        n = self.p.shape[1]
        mode = 'inertial' if self.method == 'separate' else self.method
        ex.vary(self.rng, str(n), BOUNDS[n], self.p, self.v, 1., mode)
        self.tables = decode(self.p)


def train(seed, explore, method, *, fixed_side=None):
    alice, bob = [Listener(seed, side, 'fixed' if side == fixed_side else method, explore)
                  for side in (0, 1)]
    notes = np.empty((BEATS+1, 2), dtype=int)
    notes[0] = alice.opening, bob.opening
    forecasts = np.empty((BEATS, 2), dtype=int)
    for t in range(BEATS):
        a, b = notes[t]
        guess_b, sing_a = alice.decide(a, b, t)
        guess_a, sing_b = bob.decide(b, a, t)
        notes[t+1] = sing_a, sing_b
        forecasts[t] = guess_a, guess_b  # both arrays in Alice, Bob note order
        alice.observe(a, sing_b)
        bob.observe(b, sing_a)
    return notes, forecasts, alice.leader(), bob.leader()


def encode(pairs):
    """One hex digit per ordered pair, with Alice's note first."""
    return ''.join('0123456789abcdef'[4*a+b] for a, b in pairs)


def record(seed, explore, method, *, fixed_side=None):
    notes, forecasts, (ap, ar), (bp, br) = train(seed, explore, method, fixed_side=fixed_side)
    def digits(row):
        return ''.join(map(str, row))
    return dict(seed=seed, explore=int(explore), method=method,
                played=encode(notes), predicted=encode(forecasts),
                alice_predict=digits(ap), alice_play=digits(ar),
                bob_predict=digits(bp), bob_play=digits(br))


def run_seed(seed):
    return [record(seed, *arm) for arm in ARMS]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='new CSV file')
    parser.add_argument('--seed', type=int, help='run just one seed')
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    seeds = SEEDS if args.seed is None else [args.seed]
    with args.output.open('x', newline='') as f, Pool(args.workers) as pool:
        writer = None
        for rows in pool.imap(run_seed, seeds):
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
                writer.writeheader()
            writer.writerows(rows)
