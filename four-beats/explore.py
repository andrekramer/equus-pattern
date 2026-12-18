"""Learn private rules for requesting a fresh reply in the reciprocal duet."""
import argparse
from multiprocessing import Pool
from pathlib import Path
import json

import numpy as np

import experiment as ex
import reciprocal as game


FITS = (70000, 71000, 72000, 73000)
OBJECTIVES = ('live', 'equal')
ROUNDS, PRACTICE, FINAL = 16, 12, 32
INPUTS = ('bias', 'missing', 'frequency', 'miss', 'repeat', 'requested')
DIM = len(INPUTS)
B, W = game.BEATS, game.WINDOW
RULES = Path(__file__).with_name('explore-rules.json')
PARENTS = np.arange(ex.SIZE-ex.KEEP) % ex.KEEP
INNOVATION = np.sqrt(1-ex.BETA**2)


class Tables:
    """Vectorise the original listener over independent matches with paired draws."""

    def __init__(self, seed, n):
        sides = [game.Listener(seed, side, 'inertial', False) for side in range(2)]
        self.opening = np.array([s.opening for s in sides])
        self.rng = [s.rng for s in sides]
        # First n rows are Alice, next n are Bob. A row is a separate duet side.
        self.p, self.v = [np.repeat(np.stack([getattr(s, attr) for s in sides]), n, axis=0)
                          for attr in ('p', 'v')]
        self.tables = game.decode(self.p)
        self.n = n
        self.counts = np.zeros((2*n, 4, 4), dtype=int)
        self.row = np.arange(2*n)

    def advance(self, own, answer, expired):
        if expired is not None:
            self.counts[self.row, expired[0], expired[1]] -= 1
        self.counts[self.row, own, answer] += 1
        scores = self.counts[self.row[:, None, None], game.KEYS, self.tables].sum(axis=2)
        order = np.argsort(-scores, axis=1, kind='stable')[:, :ex.KEEP]
        keep = self.row[:, None], order
        self.p[:, :ex.KEEP] = self.p[keep]
        self.v[:, :ex.KEEP] = self.v[keep]
        # Same 18 Gaussian draws and two new tables as experiment.vary per side.
        noise = np.stack([rng.normal(size=(len(PARENTS), 4)) for rng in self.rng])
        fresh = np.stack([rng.uniform(-np.pi, np.pi, (2, 4)) for rng in self.rng])
        v = (ex.BETA*self.v[:, PARENTS] + INNOVATION*np.repeat(noise, self.n, axis=0))
        turns = self.p[:, PARENTS] + game.BOUNDS[4][2]*v
        self.p[:, ex.KEEP:] = (turns + np.pi) % (2*np.pi) - np.pi
        self.p[:, -2:] = np.repeat(fresh, self.n, axis=0)
        self.v[:, ex.KEEP:] = v
        self.v[:, -2:] = np.repeat(noise[:, -2:], self.n, axis=0)
        self.tables = game.decode(self.p)


def choose(weights, counts, regular, own, last_miss, requests):
    """Use only completed prompts and the leader's proposed reply, never the fresh one."""
    bias, missing, frequency, miss, repeat, requested = weights.T
    exposure = counts.sum(axis=-1)
    value = (bias + missing * (exposure == 0).mean(axis=1)
             + frequency * (exposure[np.arange(len(own)), regular] / W)
             + miss * last_miss + repeat * (regular == own)
             + requested * (requests / W))
    return value > 0


def duet(seed, rules, masks=None):
    """One training seed, many matched duets. Return arrays in player, duet, time order."""
    _, n, _ = rules.shape
    pop = Tables(seed, n)
    row = pop.row
    other = (row+n) % (2*n)
    weights = rules.reshape(2*n, DIM)
    notes = np.empty((2*n, B+1), dtype=int)
    notes[:, 0] = np.repeat(pop.opening, n)
    forecast = np.empty((2*n, B), dtype=int)
    probes = np.empty((2*n, B), dtype=bool)
    changed = np.empty_like(probes)
    missed = np.zeros(2*n, dtype=bool)
    requests = np.zeros(2*n, dtype=int)
    for t in range(B):
        own = notes[:, t]
        heard = own[other]
        forecast[:, t] = pop.tables[row, 0, own]
        regular = pop.tables[row, 0, heard]
        if masks is None:
            ask = choose(weights, pop.counts, regular, own, missed, requests)
        else:
            ask = masks[:, :, t].ravel()
        probes[:, t] = ask
        notes[:, t+1] = np.where(ask, pop.tables[row, -1, heard], regular)
        changed[:, t] = notes[:, t+1] != regular
        answer = notes[other, t+1]
        missed = forecast[:, t] != answer
        expired = None
        requests += ask
        if t >= W:
            expired = (notes[:, t-W], notes[other, t-W+1])
            requests -= probes[:, t-W]
        pop.advance(own, answer, expired)
    return tuple(arr.reshape(2, n, -1) for arr in
                 (notes, forecast, probes, changed, pop.tables[:, 0]))


def private_scores(result, objective):
    notes, forecasts = result[:2]
    hits = forecasts == notes[::-1, :, 1:]
    if objective == 'live':
        return hits.mean(axis=-1)
    if objective != 'equal':
        raise ValueError(objective)
    prompts = notes[:, :, :-1, None] == game.KEYS
    right = (prompts & hits[..., None]).sum(axis=2)
    return (right / np.maximum(1, prompts.sum(axis=2))).mean(axis=-1)


def tournament(rules, seeds, rng, objective):
    """Each player competes on its own history with a fresh opponent permutation."""
    scores = np.zeros((2, ex.SIZE))
    for seed in seeds:
        opponents = rng.permutation(ex.SIZE)
        pairings = np.stack((rules[0], rules[1, opponents]))
        a, b = private_scores(duet(seed, pairings), objective)
        scores[0] += a
        scores[1, opponents] += b
    return scores / len(seeds)


def fit(job):
    seed, objective = job
    rng = np.random.default_rng([seed, 0])
    opponents = np.random.default_rng([seed, 1])
    shape = (2, ex.SIZE, DIM)
    rules, velocity = rng.normal(size=shape), rng.normal(size=shape)
    initial = rules[:, 0].copy()
    sides = np.arange(2)[:, None]
    first = seed + 1
    for g in range(ROUNDS):
        if g:
            velocity[:, ex.KEEP:] = (ex.BETA*velocity[:, PARENTS]
                                     + INNOVATION*rng.normal(size=(2, len(PARENTS), DIM)))
            rules[:, ex.KEEP:] = rules[:, PARENTS] + .3*velocity[:, ex.KEEP:]
            rules[:, -2:] = rng.normal(size=(2, 2, DIM))
            velocity[:, -2:] = rng.normal(size=(2, 2, DIM))
        scores = tournament(rules, range(first, first+PRACTICE), opponents, objective)
        first += PRACTICE
        order = np.argsort(-scores, axis=1, kind='stable')
        rules, velocity = rules[sides, order], velocity[sides, order]
    scores = tournament(rules, range(first, first+FINAL), opponents, objective)
    index = scores.argmax(axis=1)
    return dict(seed=seed, objective=objective, initial=initial.tolist(),
                weights=rules[np.arange(2), index].tolist(),
                selection_scores=scores.max(axis=1).tolist())


def load(path=RULES):
    data = json.loads(path.read_text())
    assert data['inputs'] == list(INPUTS)
    assert [(r['seed'], r['objective']) for r in data['fits']] == jobs()
    return data['fits']


def jobs():
    return [(seed, obj) for seed in FITS for obj in OBJECTIVES]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--output', type=Path, help='create new JSON, otherwise verify saved fits')
    args = parser.parse_args()
    with Pool(args.workers) as pool:
        fitted = []
        for item in pool.imap(fit, jobs()):
            print(item['seed'], item['objective'], item['selection_scores'], flush=True)
            fitted.append(item)
    if args.output:
        with args.output.open('x') as out:
            json.dump(dict(inputs=INPUTS, fits=fitted), out, indent=2)
            out.write('\n')
    else:
        assert fitted == load()
        print('Reproduced all exploration rules')
