"""Check the arithmetic R-rule modification on the existing three-way histories.

Run python3 check_reversible.py with the standard library. No output files.
"""
from fractions import Fraction
from math import fsum, log

from three_way import (DEPTH, PRIOR, TURNS, TargetMiss, binary_kl, check_close,
                       chevron, histories, matched)


def report(p, ell, n):
    """Carry a probability and the supplied log likelihood ratio only."""
    if not isinstance(n, int) or n < 1 or not (0 < p < 1 and abs(ell) < 4*n):
        raise ValueError("Need n positive, p interior and |ell| < 4n")
    u = ell / (4*n)
    red, blue = (1+u)**2, (1-u)**2
    for _ in range(n):
        x, y = p*red, (1-p)*blue
        p = x / (x+y)
        if not 0 < p < 1:
            raise ArithmeticError("Rounding lost an interior probability")
    return p


def compare(nodes, n):
    """Use each rule's own incoming forecast on every prefix."""
    new, old = {"": PRIOR}, {"": PRIOR}
    balanced, errors = [], []
    for node in nodes:
        h, a, b = node.history, node.a, node.b
        p = new[h[:-1]]
        ell = log(a/b)
        q = new[h] = report(p, ell, n)
        r = old[h] = matched(old[h[:-1]], a, b, n).vote
        check_close(report(q, -ell, n), p, 1e-13)
        # The bound compares a single report at the SAME incoming prior.
        ref = chevron(p, a, b)
        if binary_kl(q, ref.vote) > ell**6 / (10368*n**4) + 1e-14:
            raise ArithmeticError("One-report KL bound exceeded")
        if len(h) == DEPTH:
            errors.append((node.mass*abs(r-node.direct.vote), node.mass*abs(q-node.direct.vote)))
            if h.count("R") == h.count("B"):
                balanced.append(abs(q-PRIOR))
    if len(balanced) != 924 or len(errors) != 4096:
        raise ArithmeticError("Incomplete replay")
    check_close(max(balanced), 0, 1e-13)
    original, reversible = (100*fsum(column) for column in zip(*errors))
    return original, reversible, max(balanced)


def alternating():
    """A stress case. Each red/blue pair has zero net evidence."""
    p = q = PRIOR
    ell = log(11/9)
    for pair in range(1, 201):
        for cue, a, b, signal in (("R", .55, .45, ell), ("B", .45, .55, -ell)):
            q = report(q, signal, 1)
            if p is not None:
                try:
                    p = matched(p, a, b, 1).vote
                except TargetMiss:
                    print("Original target first misses at pair", pair, cue)
                    p = None
        check_close(q, PRIOR, 1e-13)
        if pair in (6, 50, 100, 200):
            print(pair, p, q)


def exact_checks():
    half = Fraction(1, 2)
    p = half
    for ell in (half, half, -2*half):
        p = report(p, ell, 1)
    if p != Fraction(59049, 119074):
        raise ArithmeticError("Mixed reports disagree with Lean")
    q = report(report(half, 2*half, 1), -2*half, 2)
    if q <= half:
        raise ArithmeticError("Unequal turn counts disagree with Lean")


if __name__ == "__main__":
    exact_checks()
    print("n, original and reversible final mean absolute error (percentage points),")
    print("maximum reversible return error (probability)")
    rows = list(histories())
    for turns in TURNS:
        print(turns, *compare(rows, turns))
    print("Red/blue pairs, original and reversible final red probability (one turn)")
    alternating()
