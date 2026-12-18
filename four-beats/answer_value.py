"""Learn private predictions of what an answer changes from completed duets."""
import argparse
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import disagreement as game
import rank_disagreement as previous
from disagreement import LENGTH, PAIRS, SLIP, T, VOTERS, W, Tables, disagreements, perform


TRAIN = range(210000, 211024)
FITS = tuple(range(220000, 236000, 1000))
SEEDS = range(240000, 240512)
TARGETS = ('benefit', 'movement', 'relief')
BASE = ('disagreement', 'retained_disagreement', 'dissent', 'leader_outputs',
        'own', 'heard', 'fixed_point', 'predicts_usual', 'predicted_after_usual',
        'offset_one', 'offset_two', 'miss', 'recent')
FEATURES = ('constant',) + BASE + tuple('disagreement_x_'+name for name in BASE)
MODEL = Path(__file__).with_name('answer-value-model.json')
RIDGE = .01


def noise(seed, n):
    # Same random tie breaking and uniform choices for every paired trajectory.
    sides = [np.random.default_rng([seed, i, 52]).gumbel(size=(T, 3)) for i in (0, 1)]
    return np.repeat(sides, n, axis=0)


def alternatives(usual):
    return (usual[:, None]+np.arange(1, 4)) % 4


def features(tables, votes, own, heard, miss, recent):
    """Only a player's own current tables and past observations enter this map."""
    row = np.arange(len(tables))
    leader = tables[:, 0]
    usual = leader[row, heard]
    q = alternatives(usual)
    answer = leader[row[:, None], q]
    voters = tables[row[:, None], :VOTERS, q]
    retained = voters[:, :, :game.ex.KEEP]
    hist = (retained[:, :, :, None] == np.arange(4)).sum(axis=2)
    k = game.ex.KEEP
    split = (k*k-(hist*hist).sum(axis=2))/(k*(k-1))
    d = votes[row[:, None], q]/PAIRS
    base = np.stack([d, split, (voters != answer[:, :, None]).mean(axis=2),
                     (leader[:, None, :] == q[:, :, None]).mean(axis=2),
                     q == own[:, None], q == heard[:, None], q == answer,
                     answer == usual[:, None], q == leader[row, usual, None],
                     q == (usual[:, None]+1) % 4, q == (usual[:, None]+2) % 4,
                     np.broadcast_to(miss[:, None], d.shape),
                     np.broadcast_to(recent[:, None]/W, d.shape)], axis=2)
    return np.concatenate([np.ones((*d.shape, 1)), base, base*d[:, :, None]], axis=2)


class Uniform:
    """Timing is learned and fixed. During collection choose a random alternative."""
    def __init__(self, seed, n, record=True):
        self.draw = noise(seed, n).argmax(axis=2)
        self.record = record
        if record:
            self.tables = np.empty((2*n, T, VOTERS, 4), np.uint8)
            self.previous = np.empty((2*n, T), bool)
            self.recent = np.empty((2*n, T), int)

    def __call__(self, t, own, heard, tables, votes, miss, recent, action):
        if self.record:
            self.tables[:, t] = tables[:, :VOTERS]
            self.previous[:, t] = miss
            self.recent[:, t] = recent
        u = tables[np.arange(len(own)), 0, heard]
        return np.where(action != u, (u+1+self.draw[:, t]) % 4, u)

    def read(self, p, r, t):
        partner = (r+len(p.notes)//2) % len(p.notes)
        return features(self.tables[r, t], p.votes[r, t], p.notes[r, t], p.notes[partner, t],
                        self.previous[r, t], self.recent[r, t])


def sample(seed, when):
    listener = Uniform(seed, when.shape[1])
    p = game.practice(seed, when, picker=listener)
    music, correct = perform(seed, p, SLIP, LENGTH)
    r, t = np.nonzero(p.changes[:, :-1])
    return listener, p, music, correct, r, t


def disagreement_after(p, r, t):
    """Immediately after the answer. The last update follows decision 96."""
    next_t = t+2
    note = p.notes[r, t+1]
    after = p.votes[r, np.minimum(next_t, T-1), note].astype(int)
    last = next_t == T
    after[last] = p.final_votes[r[last], note[last]]
    return after


def effects(seed, notes, music, leaders, after, side, t):
    """One event per duet column. Only the listener's answer at t+1 is withheld."""
    n = len(t)
    pop = Tables(seed, n)
    row = np.arange(n)+side*n
    other = (pop.row+n) % (2*n)
    hidden_votes = np.empty(n, int)
    for j in range(T):
        own, reply = notes[:, j], notes[other, j+1]
        hidden = row[j == t+1]
        pop.counts[hidden, own[hidden], reply[hidden]] -= 1
        expired = None
        if j >= W:
            expired = notes[:, j-W], notes[other, j-W+1]
            done = row[j-W == t+1]
            pop.counts[done, expired[0][done], expired[1][done]] += 1
        pop.advance(own, reply, expired)
        if len(hidden):
            hidden_votes[j == t+1] = disagreements(pop.tables[hidden])[np.arange(len(hidden)), own[hidden]]
    current, actual = music[row, :-1], music[other[row], 1:]
    real = np.take_along_axis(leaders, current, axis=1)
    masked = np.take_along_axis(pop.tables[row, 0], current, axis=1)
    gain = (real == actual).sum(axis=1) - (masked == actual).sum(axis=1)
    movement = (real != masked).sum(axis=1)
    return np.column_stack((gain, movement, hidden_votes-after))


def training_rows(seed, when):
    listener, p, music, _, r, t = sample(seed, when)
    n = when.shape[1]
    side, pair = np.divmod(r, n)
    # Training uses only the chosen note and the questioner's own observations.
    index = (p.notes[r, t+1]-p.usual[r, t]-1) % 4
    x = listener.read(p, r, t)[np.arange(len(t)), index]
    columns = np.r_[pair, pair+n]
    y = effects(seed, p.notes[columns], music[columns], p.tables[r],
                disagreement_after(p, r, t), side, t)
    return side, x, y


def moments(seed):
    side, x, y = training_rows(seed, previous.timing())
    values = np.hstack([x, y])
    return np.stack([values[side == s].T @ values[side == s] for s in (0, 1)])


def fit(matrix):
    """Ridge on standardised inputs, converted back to raw feature units."""
    m = len(matrix)-len(TARGETS)
    gram = matrix[:m, :m]
    n = gram[0, 0]
    scale = np.diag(gram)-gram[0]**2/n
    weights = np.linalg.solve(gram+RIDGE*np.diag(scale), matrix[:m, m:])
    return dict(questions=int(n), average=(matrix[0, m:]/n).round(10).tolist(),
                weights=weights.round(10).tolist())


def load(path=MODEL):
    data = json.loads(path.read_text())
    assert data['features'] == list(FEATURES) and data['targets'] == list(TARGETS)
    return np.array([s['weights'] for s in data['sides']])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--output', type=Path, help='create new model, otherwise verify')
    args = parser.parse_args()
    with Pool(args.workers) as pool:
        matrices = sum(pool.imap(moments, TRAIN))
    data = dict(features=list(FEATURES), targets=list(TARGETS), ridge=RIDGE,
                sides=[fit(matrix) for matrix in matrices])
    if args.output:
        with args.output.open('x') as out:
            json.dump(data, out, indent=2)
            out.write('\n')
    else:
        assert json.loads(MODEL.read_text()) == data
    for name, side in zip(('Alice', 'Bob'), data['sides']):
        print(name, side['questions'], side['average'])
