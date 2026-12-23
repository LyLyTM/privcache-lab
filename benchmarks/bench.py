"""Benchmark tables for privcache-lab.  Run: python3 -m benchmarks.bench"""
from fractions import Fraction
from itertools import product

from privcache.core import (
    threshold, cutset_rate, man_envelope_rate, uncoded_rate,
    man_cutset_cache, privacy_premium, convex_hull_rate,
    man_decode_ok, man_rate_simulated, privacy_audit, scheme_costs,
    candidate_count_distribution, oblivious_decode_ok, oblivious_cost,
    distinct_demand_stats,
)


def f(x):
    return f"{float(x):.4f}"


def table1():
    print("== 1. Threshold M* vs non-private MAN cut-set cache ==")
    print("N K   M*        M*_float  M_man     premium   R(M*)")
    for N, K in [(3, 3), (3, 4), (4, 4), (5, 5), (3, 10), (10, 3),
                 (10, 10), (20, 20)]:
        print(N, K, str(threshold(N, K)).rjust(9), f(threshold(N, K)),
              str(man_cutset_cache(N, K)).rjust(8),
              str(privacy_premium(N, K)).rjust(9),
              cutset_rate(N, threshold(N, K)))


def table2():
    print("\n== 2. Asymptotics of the privacy premium ==")
    print("N=K: premium = 1/(N^2-N+1); M*-(N-1):")
    for n in (3, 5, 10, 50, 100):
        print(f"  N=K={n}: premium={f(privacy_premium(n, n))} "
              f"M*-(N-1)={f(threshold(n, n) - (n - 1))}")
    print("K fixed, N grows (M*/N -> (K-1)/K):")
    for N in (3, 10, 100, 1000):
        print(f"  N={N} K=3: M*/N={f(threshold(N, 3) / N)}")
    print("N fixed, K grows (M* -> N):")
    for K in (3, 10, 100, 1000):
        print(f"  N=3 K={K}: M*={f(threshold(3, K))}")


def table3():
    print("\n== 3. N=K=3 tradeoff: cut-set / MAN / uncoded / private toys ==")
    otp_pts = [scheme_costs(3, 3, t)["otp"] for t in (0, 1, 2, 3)]
    obl_pts = [oblivious_cost(3, 3, t) for t in (0, 1, 2, 3)]
    print("M        cut-set  MAN-env  uncoded  otp-hull  oblivious-hull")
    for M in [Fraction(1), Fraction(27, 19), Fraction(3, 2), Fraction(2),
              Fraction(15, 7), Fraction(5, 2), Fraction(3)]:
        print(str(M).rjust(7), f(cutset_rate(3, M)).rjust(8),
              f(man_envelope_rate(3, 3, M)).rjust(8),
              f(uncoded_rate(3, 3, M)).rjust(8),
              f(convex_hull_rate(otp_pts, M)).rjust(9),
              f(convex_hull_rate(obl_pts, M)).rjust(14))
    print("(abstract: exact private tradeoff known M=27/19..3, "
          "breakpoint 15/7; R(27/19) not in abstract)")


def table4():
    print("\n== 4. MAN simulation: decode every demand vector ==")
    for (N, K) in [(3, 3), (4, 4)]:
        for t in (1, 2):
            ok = all(man_decode_ok(N, K, t, d)
                     for d in product(range(N), repeat=K))
            print(f"N=K={N} t={t}: demands={N**K} decode_all={ok} "
                  f"R_sim={man_rate_simulated(N, K, t)} "
                  f"R_formula={Fraction(K - t, t + 1)}")


def table5():
    print("\n== 5. Privacy audit, MAN (labels stripped, exact posterior) ==")
    for t, p in [(1, 2), (1, 3), (2, 2)]:
        r = privacy_audit(3, 3, t, p, scheme="man")
        print(f"t={t} GF({p}): postH={r['mean_posterior_entropy']:.4f} "
              f"priorH={r['prior_entropy']:.4f} "
              f"support={f(r['mean_support'])} "
              f"full_support={f(r['frac_support_full'])} "
              f"unique={r['frac_unique']} dist_depends={r['dist_depends']}")


def table6():
    print("\n== 6. Masked schemes: audit + cost (t=1, GF(2) audit) ==")
    costs = scheme_costs(3, 3, 1)
    for scheme in ("subset", "otp"):
        r = privacy_audit(3, 3, 1, 2, scheme=scheme)
        M, R = costs[scheme]
        print(f"{scheme}: M={M} R={R} postH={r['mean_posterior_entropy']:.4f} "
              f"dist_depends={r['dist_depends']} "
              f"decodable_without_labels={scheme == 'otp'}")
    M, R = oblivious_cost(3, 3, 1)
    print(f"oblivious: M={M} R={R} broadcast demand-independent "
          f"(dist identical by construction) "
          f"decode_rank_ok={oblivious_decode_ok(3, 3, 1)}")


def table7():
    print("\n== 7. Decoding ambiguity without demand labels (t=1) ==")
    for p in (2, 3, 5, 7, 101):
        d = candidate_count_distribution(3, p)
        guess = sum(v / k for k, v in d.items())
        print(f"GF({p}): candidates " +
              " ".join(f"{k}:{f(v)}" for k, v in d.items()) +
              f"  P(guess correct)={f(guess)}")
    print("Identifying the candidate (e.g. via parity) reveals the "
          "other user's demand exactly: privacy vs decodability.")


def table8():
    print("\n== 8. Exploiting repeated demands leaks through rate ==")
    for name, probs in [("uniform", [Fraction(1, 3)] * 3),
                        ("skewed 6/3/2", [Fraction(6, 11), Fraction(3, 11),
                                           Fraction(2, 11)])]:
        dist, msgs = distinct_demand_stats(3, 3, probs)
        e = sum(k * v for k, v in msgs.items())
        print(f"{name}: E[pair messages]={f(e)} (worst case 3) "
              f"P(0 msgs)={f(msgs[0])} P(3 msgs)={f(msgs[3])} "
              f"distinct dist=" +
              " ".join(f"{k}:{f(v)}" for k, v in dist.items()))
    print("Message count 0 tells user 0 both others demanded its file; "
          "count itself is a privacy channel.")


if __name__ == "__main__":
    table1(); table2(); table3(); table4()
    table5(); table6(); table7(); table8()
