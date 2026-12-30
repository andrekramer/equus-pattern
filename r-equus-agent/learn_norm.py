"""One hand, a signed counter and the bill for the last actual decision."""

from collections import defaultdict
from functools import lru_cache
from math import fsum, isclose, log
from typing import NamedTuple

from one_hand import Policy, State, TICKS, initial, probability, step

NEVER = 13    # The longest live counter is 11, plus the current cue.
OPTIONS = (*range(1, 9), NEVER)
JOBS = (("fair", .5, .5, 3/8), ("leave", .5, .01, 1/8),
        ("steady", .99, .99, 3/16), ("switch", .99, .01, 1/16),
        ("certain", 1., .99, 3/16), ("escape", 1., .01, 1/16))


class Gate(NamedTuple):
    half_pass: int
    half_miss: int
    colour_pass: int
    colour_miss: int

    def label(self):
        return "/".join("N" if h == NEVER else str(h) for h in self)

    def without_bills(self):
        return fixed(self.half_pass, self.colour_pass)


def fixed(half, colour):
    return Gate(half, half, colour, colour)


def start_at(p):
    return initial(Policy("gate"), p)


@lru_cache(maxsize=None)
def cost(k, q):
    return fsum(x * log(x/y) for x, y in ((k, q), (1-k, 1-q)) if x)


def miss_chance(k, q):
    return .05 + .90 * cost(k, q) / log(100)


@lru_cache(maxsize=None)
def transition(state, cue, threshold):
    """Use the previous experiment's turn, protection and reopening exactly."""
    move = step(Policy("gate", threshold=threshold), state, cue)
    # Only the longer, cue-only oracle needs to retain more than seven.
    cap = 11 if 8 < threshold < NEVER else 7
    if abs(move.state.run) > cap:
        run = cap if move.state.run > 0 else -cap
        move = move._replace(state=State(move.state.value, run))
    return move


def choose(gate, state, cue, last_miss):
    """The policy has no access to the target, score or time."""
    offset = 0 if probability(state.value) == .5 else 2
    return transition(state, cue, gate[offset + int(last_miss)])


def replay(gate, start, cues, bills):
    """A bill is attached to the decision that produced it, never seen earlier."""
    state, last_miss = start_at(start), False
    for cue, miss in zip(cues, bills):
        move = choose(gate, state, cue, last_miss)
        yield move
        state, last_miss = move.state, miss


class Score(NamedTuple):
    cost: float
    holds: float
    releases: float
    resets: float
    kept: float
    any_blue: float
    sustained: float
    delay: float

    @property
    def charged(self):
        return self.cost + .01*(self.holds + self.releases)


def possible_moves(gate, state, cue, previous_q, random_miss):
    """Integrate the last bill only when it can change the next move.

    Given the previous action, its bill is independent of the previous path.
    At a hidden job change that bill still belongs to the old job.
    """
    passed = choose(gate, state, cue, False)
    failed = choose(gate, state, cue, True)
    if previous_q is None or passed == failed:
        yield passed, 1.
    else:
        miss = (miss_chance(probability(state.value), previous_q)
                if random_miss is None else random_miss)
        yield passed, 1-miss
        yield failed, miss


def evaluate(gate, start, q, ticks=TICKS, prefix="", warm=0, random_miss=None):
    """Exact propagation, merging histories with the same state and score flags.

    A tail of -1 means no blue majority so far. warm conditions on keeping
    half during an earlier fair interval, without clearing the pending votes.
    """
    law = {(start_at(start), -1, True): 1.}
    if warm and start != .5:
        raise ValueError("warm-up must start at half")
    previous_q = None
    survived = 1.
    costs = holds = releases = resets = 0.
    for t in range(-warm, ticks):
        if t == 0 and warm:
            # Warm-up branches that already left half were discarded below.
            survived = fsum(law.values())
            if not survived:
                return 0., None
            law = {key: w/survived for key, w in law.items()}
        target = .5 if t < 0 else q
        blue = {.5: .5, .01: .9, .99: .1}[target]
        readings = (("B", blue), ("R", 1-blue))
        if 0 <= t < len(prefix):
            readings = ((prefix[t], 1.),)
        nxt = defaultdict(float)
        for (state, tail, kept), mass in law.items():
            for cue, chance in readings:
                for move, weight in possible_moves(gate, state, cue, previous_q, random_miss):
                    w = mass * chance * weight
                    if move.red < .5:
                        new_tail = max(0, tail) + 1
                    else:
                        new_tail = min(0, tail)
                    stayed = kept and move.event == "hold"
                    if t < 0 and not stayed:
                        continue
                    nxt[move.state, new_tail, stayed] += w
                    if t >= 0:
                        costs += w * cost(move.red, target)
                        holds += w * (move.event == "hold")
                        releases += w * (move.event in ("reset", "release"))
                        resets += w * (move.event == "reset")
        law = nxt
        previous_q = target
    assert isclose(fsum(law.values()), 1., abs_tol=1e-12)
    kept = fsum(w for (_, _, k), w in law.items() if k)
    alarm = fsum(w for (_, n, _), w in law.items() if n >= 0)
    sustained = fsum(w for (_, n, _), w in law.items() if n >= 3)
    delay = ticks - fsum(n*w for (_, n, _), w in law.items() if n >= 3)
    return survived, Score(costs, holds, releases, resets, kept, alarm, sustained, delay)
