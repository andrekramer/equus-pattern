"""Evolve retention and recall inside the existing population of spinning teams.

Each rule sees payoffs and the teams' own responses. The partner alone knows
the arrangement. No collection of past teams exists outside the 24 places.
"""
import argparse
import json
from pathlib import Path

import numpy as np

import experiment as ex
import switch as sw


TEAMS, PARENTS = ex.SIZE, ex.KEEP
END = TEAMS - 2                    # two immigrants in the original search
CHILDREN = END - PARENTS
PARAMS = 8                         # four turns, four retentions
DIM = 9                            # four keep and five recall coefficients
SCALE = ex.BATCH * ex.BEATS / 2    # maximum payoff on a balanced batch
LOW, HIGH, STEP = ex.layout('4')


def gather(a, order):
    return a[np.arange(len(a))[:, None], order]


def similarity(m, reference):
    return (m * gather(m, reference[:, None])).sum(axis=2)


FITS = (12000, 13000, 14000, 15000)
ROUNDS, LIVES, VALIDATE = 16, 5, 12


class Teams:
    """One independent 24-place population per row, with common random draws."""

    def __init__(self, seed, rules, control='learned', rate=None, parents=PARENTS):
        if not 1 <= parents <= END:
            raise ValueError('Invalid count of breeding places')
        self.parents, self.children = parents, END - parents
        self.rules = np.atleast_2d(np.asarray(rules, float))
        self.n = len(self.rules)
        self.control = np.broadcast_to(control, (self.n,))
        self.rate = rate
        self.rng = np.random.default_rng([seed, 2])
        self.scales = np.random.default_rng([seed, 4])
        self.sham = np.random.default_rng([seed, 6])
        shape = (TEAMS, PARAMS)
        self.p = np.repeat(self.rng.uniform(LOW, HIGH, shape)[None], self.n, axis=0)
        self.v = np.repeat(self.rng.normal(size=shape)[None], self.n, axis=0)
        self.peak = np.full((self.n, TEAMS), -1.)
        self.last = self.peak.copy()
        self.idle = np.zeros_like(self.peak, dtype=bool)
        self.started = False

    def propose(self):
        """Use the same mutation draws as switch.py. Idle teams displace offspring."""
        parent = np.arange(TEAMS - self.parents) % self.parents
        step = 10. ** self.scales.uniform(-3., 0., (len(parent), 1))
        noise = self.rng.normal(size=(len(parent), PARAMS))
        v = ex.BETA*self.v[:, parent] + np.sqrt(1 - ex.BETA**2)*noise
        p = self.p[:, parent] + step*STEP*v
        p[:, :, :4] = (p[:, :, :4] + np.pi) % (2*np.pi) - np.pi
        p = np.clip(p, LOW, HIGH)
        p[:, -2:] = self.rng.uniform(LOW, HIGH, (2, PARAMS))
        v[:, -2:] = noise[-2:]
        vacant = ~self.idle[:, self.parents:]
        self.p[:, self.parents:][vacant] = p[vacant]
        self.v[:, self.parents:][vacant] = v[vacant]
        self.peak[:, self.parents:][vacant] = -1.

    def play(self, cues, reward, *, hold=False):
        """Return the incumbent's realised payoff and whether a sleeper took over."""
        if self.started:
            self.propose()
        self.started = True
        matrices = ex.response('4', self.p.reshape(-1, PARAMS)).reshape(self.n, TEAMS, 4, 4)
        active = ~self.idle
        scores = np.full_like(self.peak, -np.inf)
        scores[active] = reward(cues @ matrices[active]) / SCALE
        prior = self.last[:, 0].copy()
        self.last[active] = scores[active]
        self.peak = np.maximum(self.peak, scores)
        rank = np.argsort(-scores, axis=1, kind='stable')
        m = matrices.reshape(self.n, TEAMS, -1)
        m = m / np.maximum(np.linalg.norm(m, axis=2, keepdims=True), 1e-15)
        c = self.rules.T[:, :, None]
        play = (c[4] + c[5]*(prior - scores[:, 0])[:, None] + c[6]*self.peak
                + c[7]*self.last + c[8]*(m*m[:, :1]).sum(axis=2))

        # Only a previously inactive team can bypass the current competition.
        # It must play the next batch before the partner can score it again.
        play[active] = -np.inf
        recall = play.max(axis=1) > 0
        blind = self.control == 'random_time'
        if blind.any():
            chance = self.sham.random(self.n) < self.rate
            recall[blind] = self.idle.any(axis=1)[blind] & chance[blind]
        parents = rank[:, :self.parents].copy()
        parents[recall, 1:] = parents[recall, :-1].copy()
        parents[recall, 0] = play.argmax(axis=1)[recall]
        if hold:
            # One selection only. Still score the incumbent and update its records.
            # Fill the other places by active rank, excluding the incumbent.
            recall.fill(False)
            parents[:, 0] = 0
            others = rank[rank != 0].reshape(self.n, TEAMS - 1)
            parents[:, 1:] = others[:, :self.parents - 1]

        # All remaining members, including those already idle, compete to stay.
        keep = (c[0] + c[1]*(self.peak - self.last) + c[2]*self.peak
                + c[3]*similarity(m, parents[:, 0]))
        eligible = np.ones_like(active)
        np.put_along_axis(eligible, parents, False, axis=1)
        keep[~eligible] = -np.inf
        count = np.minimum((keep > 0).sum(axis=1), self.children)
        blind = self.control == 'random_keep'
        if blind.any():
            keep[blind] = np.where(eligible[blind], self.sham.random(keep[blind].shape), -np.inf)
        rest = np.argsort(-keep, axis=1, kind='stable')[:, :TEAMS-self.parents]
        # Right-align the highest-ranked sleepers, preserving the first offspring.
        rest[:, :self.children] = rest[:, :self.children][:, ::-1].copy()
        order = np.column_stack((parents, rest))
        self.p, self.v = gather(self.p, order), gather(self.v, order)
        self.peak, self.last = gather(self.peak, order), gather(self.last, order)
        self.idle.fill(False)
        self.idle[:, self.parents:END] = np.arange(self.children, 0, -1) <= count[:, None]
        return scores[:, 0], recall


def walk(seed, rules, orders, control='learned', rate=None):
    """The caller supplies feedback. The order sequence never reaches Teams."""
    data = np.random.default_rng([seed, 1])
    pop = Teams(seed, rules, control, rate)
    for order in orders:
        x = ex.phrases(data, ex.TRAIN, ex.BATCH)
        payoff, recalled = pop.play(x, sw.partner(x, order))
        yield pop, payoff, recalled


def practice(seed):
    """A random initial arrangement and irregular changes, unrelated to test clocks."""
    rng = np.random.default_rng([seed, 7])
    order = int(rng.integers(2))
    history = ''
    while len(history) < 180:
        history += 'AB'[order] * int(rng.integers(14, 38))
        order = 1 - order
    return history[:180]


def fitness(seed, rules):
    # Only the score earned by the team chosen BEFORE this batch is counted.
    total = np.zeros(len(rules))
    for _, payoff, _ in walk(seed, rules, practice(seed)):
        total += payoff
    return total


def sample_rules(rng, n):
    w = rng.normal(size=(n, DIM))
    w[:, [1, 5]] = rng.choice([-1., 1.], (n, 2))
    w[:, [0, 4]] = -w[:, [1, 5]] * rng.random((n, 2))
    w[:, [2, 3, 6, 7, 8]] *= .15
    return w


def evolve(seed, rounds=ROUNDS, lives=LIVES):
    """Inertial VSR applied to rules. Fit only on the payoffs of fresh lifetimes."""
    rng = np.random.default_rng([seed, 8])
    w = sample_rules(rng, 192)
    initial = w[0].copy()
    v = rng.normal(size=w.shape)
    parent = np.arange(CHILDREN) % PARENTS
    trace = []
    for g in range(rounds):
        if g:
            noise = rng.normal(size=(CHILDREN, DIM))
            v[PARENTS:END] = ex.BETA*v[parent] + np.sqrt(1 - ex.BETA**2)*noise
            steps = 10.**rng.uniform(-1.3, 0., (CHILDREN, 1))
            w[PARENTS:END] = w[parent] + steps*v[PARENTS:END]
            w[END:] = sample_rules(rng, 2)
            v[END:] = rng.normal(size=(2, DIM))
        seeds = [seed + g*lives + i for i in range(lives)]
        payoff = sum(fitness(s, w) for s in seeds)
        rank = np.argsort(-payoff, kind='stable')
        w, v = w[rank[:TEAMS]], v[rank[:TEAMS]]
        trace.append([float(payoff.mean()), float(payoff[rank[0]])])
    # Pick one of the last generation on separate practice histories. The
    # unselected starting rule and ordinary VSR get the very same histories.
    compare = np.vstack((w, initial, np.zeros(DIM)))
    validation = sum(fitness(seed + 200 + i, compare) for i in range(VALIDATE))
    winner = validation[:TEAMS].argmax()
    return dict(seed=seed, rounds=rounds, lives=lives, rule=w[winner].tolist(),
                initial=initial.tolist(), validation=validation.tolist(), trace=trace)


def read_rules():
    path = Path(__file__).with_name('retention-rules.json')
    return json.loads(path.read_text())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='refit and write to a new path')
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error(f'{args.output} already exists')
    if args.output:
        fits = []
        for seed in FITS:
            fits.append(evolve(seed))
            print('Trained rule', seed, np.round(fits[-1]['rule'], 3), flush=True)
        with args.output.open('x') as out:
            json.dump(fits, out, indent=2)
            out.write('\n')
    else:
        for fit in read_rules():
            print(fit['seed'], np.round(fit['rule'], 3))
