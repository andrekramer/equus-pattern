"""Two fixed host rules, one opportunity to keep a comparison. See monty-hall-protocol.md."""

import csv
from itertools import permutations
from math import cos, pi, sin, sqrt
from random import Random
import sys
from typing import NamedTuple

from one_hand import Policy, State, step

HOSTS = ("informed", "random")
SEEDS = range(910000, 910064)
ROUNDS = {"practice": 2048, "selection": 4096, "forecast": 4096, "decision": 4096}
QUESTIONS = ("pool", "first_mark", "first_position", "opening_mark", "opening_position")
READOUTS = ("frequency", "raw", "corrected")
MARGIN = 0.02
RULE = Policy("original", 0.05)
LAYOUTS = tuple(permutations(range(3)))


class Event(NamedTuple):
    mark: object
    position: int


class View(NamedTuple):
    first: Event | None
    opening: Event
    closed: tuple[Event, Event]


def reveal(host, first, car, coin):
    """Return the original position opened. Only the informed host checks the car."""
    eligible = [d for d in range(3) if d != first and (host == "random" or d != car)]
    return eligible[coin % len(eligible)]


def display(marks, first, opened, order):
    """The permutation lists the old positions from left to right in the new display."""
    closed = tuple(Event(marks[d], pos) for pos, d in enumerate(order) if d != opened)
    return View(Event(marks[first], first), Event(marks[opened], opened), closed)


def matches(view, candidate):
    """The only features received by a hand. Pool always uses its first slot."""
    a, b = view.first, view.opening
    return (False, a is not None and candidate.mark == a.mark,
            a is not None and candidate.position == a.position,
            candidate.mark == b.mark, candidate.position == b.position)


def point(pair, left, right, tie):
    """Point to a display slot, using just the two predictions and a fair tie draw."""
    a, b = pair[left], pair[right]
    return tie if a == b else int(b > a)


def select(errors):
    """First minimum in the protocol order. Ties at the hurdle stay pooled."""
    best = min(range(1, len(errors)), key=errors.__getitem__)
    return best if errors[0] - errors[best] > MARGIN else 0


class Trial:
    """World and scorer. A rejected round never passes to the learner."""

    def __init__(self, seed, host, phase):
        def stream(role):
            return Random(f"monty/{seed}/{host}/{phase}/{role}")
        self.world, self.touch, self.choice = map(stream, ("world", "touch", "choice"))
        self.host = host
        self.rejected = 0

    def play(self, n):
        for _ in range(n):
            while True:
                car = self.world.randrange(3)
                first = self.touch.randrange(3)
                opened = reveal(self.host, first, car, self.world.randrange(2))
                if opened != car:
                    break
                self.rejected += 1
            # Opaque, fresh tokens. Neither position nor attempt number in a mark.
            marks = tuple(object() for _ in range(3))
            view = display(marks, first, opened, self.world.choice(LAYOUTS))
            yield view, self.choice.randrange(2), marks[car]

    def random_plays(self, n):
        for view, chosen, prize in self.play(n):
            door = view.closed[chosen]
            yield matches(view, door), int(door.mark == prize)


class Hand:
    def __init__(self):
        self.n = self.wins = 0
        self.state = State(pi / 4)

    def add(self, win):
        self.n += 1
        self.wins += win
        self.state = step(RULE, self.state, "R" if win else "B").state

    def forecasts(self):
        angle = self.state.value
        c = cos(angle)
        return (self.wins / self.n if self.n else 0.5, c*c, c / (c + sin(angle)))


def train(plays):
    hands = [[Hand()] for _ in QUESTIONS]
    for pair in hands[1:]:
        pair.append(Hand())
    for record, win in plays:
        for pair, flag in zip(hands, record):
            pair[flag].add(win)
    return hands


def errors(plays, forecasts):
    """Count the tried doors only. Frozen squared errors are additive within cells."""
    counts = [[[0, 0], [0, 0]] for _ in QUESTIONS]
    n = 0
    for record, win in plays:
        n += 1
        for pair, flag in zip(counts, record):
            pair[flag][win] += 1

    def mse(q, pair):
        return sum(losses * p**2 + wins * (1-p)**2
                   for p, (losses, wins) in zip(pair, counts[q])) / n
    return [[mse(q, pair) for q, pair in enumerate(row)] for row in forecasts]


def decisions(plays, forecasts):
    """Score all frozen rules offline. The masked and intact choices share the tie draw."""
    # Aggregate only for evaluation. The hand sees two match bits and no hidden labels.
    hist = [dict() for _ in QUESTIONS]
    for view, tie, prize in plays:
        masked = view._replace(first=None)
        left, right = view.closed
        columns = zip(matches(view, left), matches(view, right),
                      matches(masked, left), matches(masked, right))
        for counts, bits in zip(hist, columns):
            cell = counts.setdefault((*bits, tie), [0, 0])
            cell[0] += int(left.mark == prize)
            cell[1] += int(right.mark == prize)

    def totals(q, pair):
        full = erased = 0
        for (a, b, ma, mb, tie), wins in hist[q].items():
            full += wins[point(pair, a, b, tie)]
            erased += wins[point(pair, ma, mb, tie)]
        return full, erased
    return [[totals(q, pair) for q, pair in enumerate(row)] for row in forecasts]


FIELDS = ("host", "seed", "readout", "question", "selected", "practice_matches",
          "p_mismatch", "p_match", "selection_mse", "test_mse", "wins", "erased_wins")


def study(seed, host, sizes=ROUNDS):
    trials = {phase: Trial(seed, host, phase) for phase in sizes}
    hands = train(trials["practice"].random_plays(sizes["practice"]))
    forecasts = [[[h.forecasts()[r] for h in pair] for pair in hands]
                 for r in range(len(READOUTS))]
    validation = errors(trials["selection"].random_plays(sizes["selection"]), forecasts)
    choices = [select(row) for row in validation]
    test = errors(trials["forecast"].random_plays(sizes["forecast"]), forecasts)
    scores = decisions(trials["decision"].play(sizes["decision"]), forecasts)
    rows = []
    for r, label in enumerate(READOUTS):
        chosen = choices[r]
        for q, name in enumerate(QUESTIONS):
            values = forecasts[r][q]
            rows.append((host, seed, label, name, int(q == chosen),
                         hands[q][1].n if q else "",
                         f"{values[0]:.12f}", f"{values[1]:.12f}" if q else "",
                         f"{validation[r][q]:.12f}", f"{test[r][q]:.12f}", *scores[r][q]))
    return rows, [t.rejected for t in trials.values()]


def main():
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow((*FIELDS, *("rejected_" + phase for phase in ROUNDS)))
    for host in HOSTS:
        for seed in SEEDS:
            rows, rejected = study(seed, host)
            for row in rows:
                output.writerow((*row, *rejected))


if __name__ == "__main__":
    main()
