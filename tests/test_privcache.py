import unittest
from fractions import Fraction
from itertools import product

from privcache.core import (
    threshold, cutset_rate, man_point, man_envelope_rate, uncoded_rate,
    man_cutset_cache, privacy_premium, convex_hull_rate,
    man_decode_ok, man_rate_simulated, privacy_audit, scheme_costs,
    candidate_count_distribution, gf_rank, oblivious_decode_ok,
    oblivious_cost, distinct_demand_stats,
)


class TestGeometry(unittest.TestCase):
    def test_threshold_33_is_breakpoint(self):
        self.assertEqual(threshold(3, 3), Fraction(15, 7))

    def test_rate_at_threshold(self):
        for N, K in [(3, 3), (4, 4), (3, 10), (10, 3), (5, 7)]:
            self.assertEqual(cutset_rate(N, threshold(N, K)),
                             Fraction(N - 1, 1 + K * (N - 1)))

    def test_premium_equal_nk(self):
        for n in range(3, 12):
            self.assertEqual(privacy_premium(n, n),
                             Fraction(1, n * n - n + 1))

    def test_man_touches_cutset_at_k_minus_1(self):
        for N, K in [(3, 3), (4, 5), (6, 3)]:
            M = man_cutset_cache(N, K)
            self.assertEqual(man_envelope_rate(N, K, M), cutset_rate(N, M))
            self.assertGreater(man_envelope_rate(N, K, M - Fraction(1, 10)),
                               cutset_rate(N, M - Fraction(1, 10)))

    def test_threshold_above_man_cache(self):
        for N in range(3, 9):
            for K in range(3, 9):
                self.assertGreater(threshold(N, K), man_cutset_cache(N, K))
                self.assertLess(threshold(N, K), N)

    def test_man_points_33(self):
        self.assertEqual([man_point(3, 3, t) for t in range(4)],
                         [(Fraction(0), Fraction(3)),
                          (Fraction(1), Fraction(1)),
                          (Fraction(2), Fraction(1, 3)),
                          (Fraction(3), Fraction(0))])

    def test_uncoded_is_k_times_cutset(self):
        self.assertEqual(uncoded_rate(3, 3, Fraction(15, 7)), Fraction(6, 7))

    def test_convex_hull(self):
        pts = [(Fraction(1), Fraction(2)), (Fraction(2), Fraction(1)),
               (Fraction(3), Fraction(0))]
        self.assertEqual(convex_hull_rate(pts, Fraction(15, 7)),
                         Fraction(6, 7))


class TestManSimulation(unittest.TestCase):
    def test_decode_all_demands_33(self):
        for t in (1, 2):
            for d in product(range(3), repeat=3):
                self.assertTrue(man_decode_ok(3, 3, t, d))

    def test_decode_all_demands_44(self):
        for t in (1, 2):
            for d in product(range(4), repeat=4):
                self.assertTrue(man_decode_ok(4, 4, t, d))

    def test_simulated_rate_matches_formula(self):
        for t in range(4):
            self.assertEqual(man_rate_simulated(3, 3, t),
                             Fraction(3 - t, t + 1))


class TestPrivacyAudit(unittest.TestCase):
    def test_man_leaks_t1(self):
        r = privacy_audit(3, 3, 1, 2, scheme="man")
        self.assertTrue(r["dist_depends"])
        self.assertLess(r["mean_posterior_entropy"], r["prior_entropy"])
        self.assertEqual(r["frac_unique"], 0)

    def test_man_t2_distribution_private(self):
        r = privacy_audit(3, 3, 2, 2, scheme="man")
        self.assertFalse(r["dist_depends"])
        self.assertEqual(r["frac_support_full"], 1)

    def test_subset_keys_perfect_privacy(self):
        r = privacy_audit(3, 3, 1, 2, scheme="subset")
        self.assertFalse(r["dist_depends"])
        self.assertAlmostEqual(r["mean_posterior_entropy"],
                               r["prior_entropy"], places=9)

    def test_otp_perfect_privacy(self):
        r = privacy_audit(3, 3, 1, 2, scheme="otp")
        self.assertFalse(r["dist_depends"])
        self.assertEqual(r["mean_support"], 9)

    def test_scheme_costs(self):
        c = scheme_costs(3, 3, 1)
        self.assertEqual(c["man"], (Fraction(1), Fraction(1)))
        self.assertEqual(c["subset"], (Fraction(5, 3), Fraction(1)))
        self.assertEqual(c["otp"], (Fraction(5, 3), Fraction(2)))


class TestDecodability(unittest.TestCase):
    def test_candidate_distribution_sums_to_one(self):
        for p in (2, 3, 5, 7):
            d = candidate_count_distribution(3, p)
            self.assertEqual(sum(d.values()), 1)

    def test_candidate_all_distinct_probability(self):
        for p in (3, 5, 7, 101):
            d = candidate_count_distribution(3, p)
            self.assertEqual(d[3], Fraction((p - 1) * (p - 2), p * p))

    def test_gf_rank(self):
        self.assertEqual(gf_rank([[1, 0], [0, 1]], 5), 2)
        self.assertEqual(gf_rank([[1, 1], [2, 2]], 5), 1)

    def test_oblivious_decodes(self):
        for t in (1, 2):
            self.assertTrue(oblivious_decode_ok(3, 3, t))
        self.assertEqual(oblivious_cost(3, 3, 1),
                         (Fraction(1), Fraction(2)))
        self.assertEqual(oblivious_cost(3, 3, 2),
                         (Fraction(2), Fraction(1)))


class TestDemandStats(unittest.TestCase):
    def test_uniform_pair_messages(self):
        _dist, msgs = distinct_demand_stats(3, 3, [Fraction(1, 3)] * 3)
        self.assertEqual(sum(k * v for k, v in msgs.items()), 2)
        self.assertEqual(msgs[0], Fraction(1, 9))

    def test_skewed_saves_messages(self):
        probs = [Fraction(6, 11), Fraction(3, 11), Fraction(2, 11)]
        _dist, msgs = distinct_demand_stats(3, 3, probs)
        self.assertLess(sum(k * v for k, v in msgs.items()), 2)


if __name__ == "__main__":
    unittest.main()
