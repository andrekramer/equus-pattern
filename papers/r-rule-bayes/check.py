"""Numerical checks for the R-rule literature note. Use Python 3, without -O."""

from itertools import product
from math import acos, asin, cos, exp, fsum, isclose, log, log1p, pi, prod, sin, sqrt

TOL = 2e-13


def posterior(p, ell):
    return p * exp(ell) / (1 - p + p * exp(ell))


def fits(p, ell):
    return -2 * sqrt(p) - TOL <= ell <= 2 * sqrt(1 - p) + TOL


def turns(p, ell, n, steps=None):
    """Return the forecast, or None at the first infeasible target."""
    if abs(ell) > 2:
        return None
    angle = acos(sqrt(p))
    for _ in range(n if steps is None else steps):
        target = angle + asin(-ell / 2)
        if not -TOL <= target <= pi / 2 + TOL:
            return None
        angle += sin(angle) * cos(angle) * sin(target - angle) / n
        assert 0 < angle < pi / 2
    return cos(angle) ** 2


def kl(r, q):
    return r * log1p((r - q) / q) + (1 - r) * log1p((q - r) / (1 - q))


def probability_bound(q, ell, n):
    a = abs(ell) * (exp(abs(ell) / 2) - 1) / 16
    return (a / n) ** 2 / (q * (1 - q))


def odds_bound(ell, n):
    return (ell / 2) ** 4 / (2 * (2 * n - 1) ** 2)


def check_rows():
    # Generate priors from chosen posteriors as well as testing a regular grid.
    # This provides exact-boundary cases in real arithmetic, in both directions.
    cases = [(i / 50, j / 20) for i in range(1, 50) for j in range(-42, 43)]
    for i in range(1, 20):
        w = i / 20
        for sign in (-1, 1):
            ell = sign * 2 * w
            for shift in (-1e-5, 0, 1e-5):
                q = w**2 + shift
                if sign > 0:
                    q = 1 - q
                cases.append((posterior(q, -ell), ell))

    feasible = tested = 0
    for p, ell in cases:
        q = posterior(p, ell)
        w = abs(ell) / 2
        for n in (1, 2, 3, 5, 9, 32, 128):
            r = turns(p, ell, n)
            tested += 1
            if n == 1:
                assert (r is not None) == fits(p, ell)
            if fits(q, ell):
                assert r is not None, (p, ell, q, n)
            if r is None:
                continue
            feasible += 1
            error = abs(log(r / (1 - r)) - log(q / (1 - q))) / 2
            assert error <= w**2 / (2 * n - 1) + TOL, (p, ell, n)
            assert -TOL <= kl(r, q) <= min(
                probability_bound(q, ell, n), odds_bound(ell, n)
            ) + TOL
    print(f"{tested} subdivisions checked, {feasible} feasible")


def check_paths(n):
    """Enumerate all paths and compare three ways to measure the excess."""
    p = ((0.8, 0.2), (0.3, 0.7))
    c = (log(2), 0.0)
    horizon = 4
    start = 0
    z = tuple(exp(-cost) for cost in c)
    rows = []
    old = new = 0.0
    for _ in range(horizon):
        ell = log(z[0] / z[1])
        next_z = tuple(fsum(p[i][j] * z[j] for j in range(2)) for i in range(2))
        q = tuple(p[i][0] * z[0] / next_z[i] for i in range(2))
        assert all(fits(qi, ell) for qi in q)
        r = tuple(turns(p[i][0], ell, n) for i in range(2))
        assert None not in r
        rows.append((r, q))
        old += max(probability_bound(qi, ell, n) for qi in q)
        new += odds_bound(ell, n)
        z = next_z

    # The optimal path law is computed independently by terminal reweighting.
    rows.reverse()
    masses, gaps, divergences, chain = [], [], [], []
    for tail in product(range(2), repeat=horizon):
        path = (start,) + tail
        edges = list(zip(path, tail))
        passive = prod(p[i][j] for i, j in edges)
        optimal = passive * exp(-c[path[-1]]) / z[start]
        candidate = prod((r[i], 1 - r[i])[j] for (i, j), (r, q) in zip(edges, rows))
        masses.append(candidate)
        gaps.append(candidate * (c[path[-1]] + log(candidate / passive)))
        divergences.append(candidate * log(candidate / optimal))
        chain.append(candidate * fsum(
            kl(r[i], q[i]) for (i, j), (r, q) in zip(edges, rows)
        ))
    gap = fsum(gaps) + log(z[start])
    assert isclose(fsum(masses), 1, abs_tol=TOL, rel_tol=0)
    assert abs(gap - fsum(divergences)) < TOL
    assert abs(gap - fsum(chain)) < TOL
    assert -TOL <= gap <= min(old, new) + TOL
    print(f"four decisions, n={n:2d}   excess={gap:.10g}   bounds={old:.10g}, {new:.10g}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so the checks are active.")
    check_rows()
    flash = -log(4)
    first_half = turns(0.6, flash, 2, steps=1)
    assert first_half is not None and not fits(first_half, flash)
    assert turns(0.6, flash, 2) is None
    print(f"60% observer after the first of two turns: {first_half:.8f}")
    for p, ell in (
        (0.8, flash), (0.6, flash), (0.2, flash), (0.8, -1.7), (0.999, flash)
    ):
        q = posterior(p, ell)
        r = turns(p, ell, 9)
        print(f"p={p}   ell={ell:.6f}   q={q:.8f}   fits at n=1,2,9",
              [turns(p, ell, n) is not None for n in (1, 2, 9)])
        if r is not None:
            print(f"n=9   forecast={r:.8f}   KL={kl(r, q):.10g}   "
                  f"bounds={probability_bound(q, ell, 9):.10g}, {odds_bound(ell, 9):.10g}")
    for n in (1, 2, 5, 9, 32):
        check_paths(n)
