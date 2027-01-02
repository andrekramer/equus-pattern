"""Independent checks for the three-way comparison. Standard library only."""

import csv
from fractions import Fraction as F
from itertools import combinations, product
from math import acos, cos, fsum, isclose, log, sin, sqrt
from pathlib import Path
import tempfile
import unittest

from three_way import (DEPTH, PRIOR, TURNS, TargetMiss, boost, chevron, flashes,
                       histories, kl, matched, study)


def euler(theta, ell, n):
    """The reduced angular equation, independent of the target and gain code."""
    for _ in range(n):
        theta -= ell*sin(2*theta)/(4*n)
    return theta


class TestComparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.out = Path(cls.directory.name)
        cls.rows = study(cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_integer_reference(self):
        seen = set()
        for node in histories():
            h = node.history
            self.assertNotIn(h, seen)
            seen.add(h)
            red, blue = h.count("R"), h.count("B")
            odds = 4 * F(11, 9)**(red-blue)
            mass = (4*F(11, 20)**red*F(9, 20)**blue
                    + F(9, 20)**red*F(11, 20)**blue)/5
            self.assertAlmostEqual(node.mass, float(mass), places=15)
            for route in (node.direct, node.boosted):
                self.assertAlmostEqual(route.vote, float(odds/(1+odds)), places=13)
                self.assertAlmostEqual(fsum(route.weights), 1.)
                self.assertGreater(min(route.weights), 0.)
        self.assertEqual(len(seen), 2**(DEPTH+1)-2)

    def test_gain_update_and_route(self):
        for n in TURNS:
            for p in (0.15, 0.5, 0.8):
                for a, b in ((0.42, 0.55), (0.55, 0.42), (1., 1.)):
                    route = matched(p, a, b, n)
                    theta = euler(acos(sqrt(p)), log(a/b), n)
                    self.assertAlmostEqual(route.vote, cos(theta)**2, places=13)
                    self.assertEqual(route.z, chevron(p, a, b).z)
                    self.assertAlmostEqual(fsum(route.weights), 1.)
                    self.assertGreaterEqual(min(route.weights), 0.)

    def test_sensors(self):
        probes = {(r["sensor"], r["turns"]): r for r in flashes()}
        for n in TURNS:
            a, b = probes["first", n], probes["half_strength", n]
            for row, z in ((a, 0.32), (b, 0.16)):
                self.assertAlmostEqual(row["chevron_vote"], 0.5)
                self.assertAlmostEqual(row["boost_vote"], 0.5)
                self.assertAlmostEqual(row["r_z"], z)
                self.assertTrue(0 < row["route_kl"] < row["bound"])
                q = row["r_vote"]
                expected = z*(q*log(2*q) + (1-q)*log(2*(1-q)))
                self.assertAlmostEqual(row["route_kl"], expected, delta=1e-14)
            self.assertEqual(a["r_vote"], b["r_vote"])
            self.assertAlmostEqual(a["route_kl"], 2*b["route_kl"], delta=1e-14)

    def test_feasibility_and_scope(self):
        self.assertIsNotNone(matched(0.5, 0.2, 0.8, 1))
        for p, a, b, n, turn in ((0.5, 0.2, 0.8, 2, 2), (0.8, 0.8, 0.2, 1, 1),
                                  (0.5, 0.01, 0.99, 8, 1)):
            with self.assertRaises(TargetMiss) as ctx:
                matched(p, a, b, n)
            self.assertEqual(ctx.exception.turn, turn)
        for rule in (chevron, boost, lambda p, a, b: matched(p, a, b, 1)):
            with self.assertRaises(ValueError):
                rule(0.8, 0., 0.2)
        with self.assertRaises(ValueError):
            matched(0.8, 0.2, 0.8, 0)

    def test_kl_direction_and_null(self):
        self.assertAlmostEqual(kl((0.5, 0.5, 0), (0.16, 0.16, 0.68)), -log(0.32))
        self.assertEqual(kl((0.16, 0.16, 0.68), (0.5, 0.5, 0)), float("inf"))
        for r in self.rows:
            self.assertLessEqual(r["max_local_ratio"], 1.)
            self.assertAlmostEqual(r["mean_own_kl"], r["mean_admission_kl"]
                                   + r["mean_weighted_vote_kl"], delta=1e-14)

    def test_balanced_histories_independently(self):
        # Stay in angle coordinates across reports, without carrying a
        # rounded probability or using the prefix tree from the experiment.
        for row in self.rows:
            votes = []
            for reds in combinations(range(12), 6):
                theta = acos(sqrt(PRIOR))
                for i in range(12):
                    ell = log(11/9) if i in reds else -log(11/9)
                    theta = euler(theta, ell, row["turns"])
                votes.append(cos(theta)**2)
            self.assertEqual(len(votes), row["balanced_count"])
            self.assertGreater(min(votes), PRIOR)
            for key, value in (("min", min(votes)), ("mean", fsum(votes)/len(votes)),
                               ("max", max(votes))):
                self.assertAlmostEqual(row["balanced_"+key], value, delta=1e-13)

    def test_history_cost_by_leaf(self):
        # Recompute the first row without grouping prefixes, using closed-form
        # exact odds and the reduced angular update for one turn.
        costs = []
        for path in product((1, -1), repeat=12):
            r = path.count(1)
            mass = 0.8*0.55**r*0.45**(12-r) + 0.2*0.45**r*0.55**(12-r)
            angle, balance, total = acos(sqrt(0.8)), 0, []
            for sign in path:
                a = 0.55 if sign == 1 else 0.45
                odds = 4*(11/9)**balance
                p = odds/(1+odds)
                exact = (p*a, (1-p)*(1-a), p*(1-a)+(1-p)*a)
                z = a*cos(angle)**2 + (1-a)*sin(angle)**2
                angle = euler(angle, sign*log(11/9), 1)
                issued = (z*cos(angle)**2, z*sin(angle)**2, 1-z)
                total.append(fsum(x*log(x/y) for x, y in zip(issued, exact)))
                balance += sign
            costs.append(mass*fsum(total)/12)
        self.assertAlmostEqual(fsum(costs), self.rows[0]["mean_own_kl"], delta=1e-14)

    def test_colour_swap(self):
        # Post-run diagnostic. Swap the prior and both likelihoods, then
        # compare throughout all prefixes for one turn per report.
        pairs = {"": (PRIOR, 1-PRIOR)}
        for node in histories():
            x, y = pairs[node.history[:-1]]
            left = matched(x, node.a, node.b, 1)
            right = matched(y, node.b, node.a, 1)
            self.assertAlmostEqual(left.z, right.z, delta=1e-13)
            self.assertAlmostEqual(left.vote + right.vote, 1., delta=1e-13)
            pairs[node.history] = left.vote, right.vote

    def test_saved_results(self):
        for filename in ("three-way.csv", "three-way-traces.csv", "three-way-flashes.csv"):
            with (self.out/filename).open() as fresh, Path(__file__).with_name(filename).open() as saved:
                new, old = list(csv.reader(fresh)), list(csv.reader(saved))
            self.assertEqual(len(new), len(old))
            self.assertEqual(new[0], old[0])
            for i, (a, b) in enumerate(zip(new, old)):
                self.assertEqual(len(a), len(b))
                for x, y in zip(a, b):
                    if x != y:
                        self.assertTrue(isclose(float(x), float(y), abs_tol=1e-13,
                                                rel_tol=1e-7), (filename, i, x, y))


if __name__ == "__main__":
    unittest.main()
