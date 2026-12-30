"""Four-way Norm experiment. See four-way-protocol.md for frozen choices."""

import csv
from pathlib import Path
import sys

import numpy as np

from evaluate_norm import populations
from learn_norm import NEVER
from train_norm import FINAL, PRACTICE, ROUNDS, SIZE, batch, tables

SEEDS = range(820000, 820064)
FAMILIES = ("run", "momentum", "balance", "both", "clock", "momentum-clock",
            "long", "fine")
SLOW = ("balance", "both", "clock", "momentum-clock")
MOMENTUM = ("momentum", "both", "momentum-clock", "fine")
FIELDS = ("half_pass", "half_miss", "colour_pass", "colour_miss",
          "half_gain", "colour_gain")
ROOT = Path(__file__).parent


def settings(name):
    levels = (*range(1, 13), 16, 17) if name == "long" else tuple(range(1, 10))
    return (levels,) * 4 + ((tuple(range(-2, 3)),) * 2 if name in SLOW else ())


def decide(name, rule, half, protected, red, fast, slow, miss, blue):
    """Threshold the current evidence using only pre-decision feedback.

    All records use signed integers. Cast the cue before doing arithmetic.
    Rule axes are (setting, seed, [candidate,] singleton).
    """
    x = 1 - 2 * blue.astype(np.int16)
    objection = half | (red == blue)
    scale = 8 if name == "fine" else 1
    if name in MOMENTUM:
        z = (2 * fast + 1) // 3 + 3 * scale * x
    else:
        z = np.where(objection, np.where(x * fast > 0, fast + x, x), 0)
    h = np.where(half, np.where(miss, rule[1], rule[0]),
                 np.where(miss, rule[3], rule[2]))
    if name in SLOW:
        h = np.clip(h + slow * np.where(half, rule[4], rule[5]), 1, 9)
    never = 17 if name == "long" else 9
    release = protected & objection & (h != never) & (x * z >= scale * h)
    hold = protected & ~release
    cap = 63 if name in ("long", "fine") else 7
    return hold, release, np.where(hold, np.clip(z, -cap, cap), 0)


def credit(name, slow, hold, miss, caps=()):
    """Optionally limit old positive credit, then count this action's bill."""
    if name not in SLOW:
        return 0
    bill = 1 if name.endswith("clock") else 1 - 2 * miss.astype(np.int8)
    old = (4 * slow + 2) // 5
    if len(caps):
        old = np.minimum(old, np.where(miss, caps[-1], caps[0]))
    return np.where(hold, np.clip(old + bill, -3, 3), 0)


def play(name, pool, examples, history=None, charges=None):
    """Reuse the original hand table. Index 1 takes an immediate turn.

    Holds keep the old angle. The fast record replaces the table's counter.
    A job can be fixed per run or supplied per tick. The optional charge table
    scores frozen gates. Selection always counts realised misses.
    """
    nxt, _, actions, meter = tables()
    protected = (actions == .5) | (actions >= .95) | (actions <= .05)
    start, jobs, cues, coins = examples
    if jobs.ndim == 2:
        jobs = np.broadcast_to(jobs[:, None, :], cues.shape)
    state = start[:, None, :]
    rule = pool.transpose(2, 0, 1)[..., None]
    fast = slow = 0
    miss = False
    losses = np.zeros(pool.shape[:2], dtype=np.int64 if charges is None else float)
    for t in range(cues.shape[1]):
        blue = cues[:, None, t, :]
        p = actions[state]
        hold, _, fast = decide(name, rule, p == .5, protected[state], p > .5,
                               fast, slow, miss, blue)
        state = np.where(hold, state, nxt[state, 1, blue])
        target = jobs[:, None, t, :]
        miss = coins[:, None, t, :] < meter[state, target]
        slow = credit(name, slow, hold, miss, rule[len(FIELDS):])
        score = miss if charges is None else charges[state, target]
        losses += score.sum(axis=2)
        if history is not None:
            history.append((actions[state], fast, slow, miss))
    return losses


def random_rules(rng, choices, n):
    return np.stack([rng.choice(levels, size=n) for levels in choices], axis=1).astype(np.int16)


def vary(rng, choices, parents):
    children = parents[rng.integers(4, size=10)].copy()
    for row in children:
        j = rng.integers(len(choices))
        row[j] = rng.choice([v for v in choices[j] if v != row[j]])
    return np.concatenate((parents, children, random_rules(rng, choices, 2)))


def train(name, seeds=SEEDS, *, choices=None, examples=batch, search_stream=None):
    if choices is None:
        choices = settings(name)
    if search_stream is None:
        search_stream = 1 + FAMILIES.index(name)
    worlds = [np.random.default_rng([seed, 0]) for seed in seeds]
    search = [np.random.default_rng([seed, search_stream]) for seed in seeds]
    pool = np.stack([random_rules(r, choices, SIZE) for r in search])
    for gen in range(ROUNDS + 1):
        data = examples(worlds, FINAL if gen == ROUNDS else PRACTICE)
        losses = play(name, pool, data)
        selected = []
        for rng, rules, scores in zip(search, pool, losses):
            parents = rules[np.lexsort((rng.random(len(scores)), scores))[:4]]
            selected.append(parents[0] if gen == ROUNDS else vary(rng, choices, parents))
        pool = np.stack(selected)
    return pool


def winners():
    groups = {name: {} for name in FAMILIES}
    with (ROOT / "four-way-rules.csv").open() as f:
        for row in csv.DictReader(f):
            name = row["family"]
            groups[name][int(row["seed"])] = tuple(int(row[k]) for k in FIELDS if row[k])
    for name, group in groups.items():
        assert sorted(group) == list(SEEDS)
        yield name, np.array([group[s] for s in SEEDS], dtype=np.int16)
    old = populations()["feedback_winner"]
    yield "old", np.array([[9 if x == NEVER else x for x in old[s]] for s in sorted(old)],
                          dtype=np.int16)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("family", "seed", *FIELDS))
    for family in FAMILIES:
        for seed, rule in zip(SEEDS, train(family)):
            writer.writerow((family, seed, *rule, *([""] * (len(FIELDS) - len(rule)))))
        sys.stdout.flush()
