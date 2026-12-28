"""SQ3 audit harness: bounds, threshold choice and the two Laplace self-checks (offline, fast)."""
import math
import unittest

import numpy as np

from audit.bounds import bonferroni_level, ceiling, cp_upper, eps_from_rates, eps_lower_bound
from audit.harness import audit, choose_threshold, seeds_for
from audit.reference import identity, laplace_count, laplace_count_buggy, pair


class Bounds(unittest.TestCase):
    def test_ceilings_match_paper(self):
        # Section 3.7: 4.91 for N = 500 and 5.60 for N = 1000.
        self.assertEqual(round(ceiling(500), 2), 4.91)
        self.assertEqual(round(ceiling(1000), 2), 5.60)

    def test_cp_upper_zero_errors_closed_form(self):
        for n in (10, 500, 1000):
            self.assertAlmostEqual(cp_upper(0, n), 1 - 0.025 ** (1 / n), places=10)
        self.assertEqual(cp_upper(7, 7), 1.0)

    def test_cp_upper_monotone(self):
        ups = [cp_upper(k, 100) for k in range(0, 101, 10)]
        self.assertEqual(ups, sorted(ups))

    def test_eps_from_rates(self):
        self.assertAlmostEqual(eps_from_rates(0.1, 0.1), math.log(9))
        self.assertEqual(eps_from_rates(0.5, 0.5), 0.0)
        self.assertEqual(eps_from_rates(0.6, 0.6), 0.0)

    def test_symmetric(self):
        a = eps_lower_bound(3, 500, 40, 500)["eps_lb"]
        b = eps_lower_bound(40, 500, 3, 500)["eps_lb"]
        self.assertAlmostEqual(a, b)

    def test_bonferroni(self):
        self.assertAlmostEqual(bonferroni_level(1), 0.975)
        self.assertLess(ceiling(500, bonferroni_level(12)), ceiling(500))


class Harness(unittest.TestCase):
    def test_seeds_distinct_and_reproducible(self):
        a, b = seeds_for(0, "thr-neg", 50), seeds_for(0, "main-neg", 50)
        self.assertEqual(a, seeds_for(0, "thr-neg", 50))
        self.assertFalse(set(a) & set(b))

    def test_threshold_separates_disjoint_scores(self):
        tau = choose_threshold(np.arange(100.0), np.arange(100.0) + 1000)
        self.assertTrue(99 < tau < 1000)

    def test_correct_laplace_below_claim(self):
        d0, d1 = pair()
        for eps in (0.5, 1.0, 2.0):
            for r in range(5):
                res = audit(laplace_count, identity, d0, d1, eps, 500, 500, seed=r)
                self.assertLessEqual(res.eps_lb, eps, (eps, r, res.as_dict()))
                self.assertFalse(res.violation)

    def test_correct_laplace_close_to_claim(self):
        d0, d1 = pair()
        res = audit(laplace_count, identity, d0, d1, 1.0, 1000, 1000, seed=0)
        self.assertGreater(res.eps_lb, 0.5)

    def test_planted_bug_detected(self):
        d0, d1 = pair()
        for r in range(5):
            res = audit(laplace_count_buggy, identity, d0, d1, 1.0, 500, 500, seed=r)
            self.assertTrue(res.violation, res.as_dict())
            self.assertLessEqual(res.eps_lb, 2.0)


if __name__ == "__main__":
    unittest.main()
