"""Demand-private coded caching, small exact reconstruction.

Reconstruction from the abstract of Xu, Cao, Chen, Xu,
"Demand-Private Coded Caching in the Large-Cache Regime"
(arXiv:2612.34606, submitted 21 Dec 2026).  Only the abstract was read.

Abstract facts used here:
  * N files, K non-colluding users, normalised cache size M per user.
  * For N, K >= 3 the optimal delivery rate equals the single-user
    cut-set bound 1 - M/N iff M >= N[1+(K-1)(N-1)]/[1+K(N-1)].
  * For N = K = 3 the exact tradeoff is known from M = 27/19 to M = 3
    with a breakpoint at M = 15/7 (the threshold formula gives 15/7).
  * Construction: random invertible transformations of cached packets
    plus MDS perturbations across adjacent layers; privacy holds for
    each user's complete observation including public decoding matrices.

Everything else in this module is an explicit small-scale model built
for measurement, not a claim about the paper's scheme:
  * exact Fraction geometry of the threshold vs the non-private MAN
    (Maddah-Ali--Niesen) envelope and uncoded delivery;
  * a finite-field MAN placement/delivery simulation (N = K = 3, 4)
    verified by decoding every demand vector;
  * an exact privacy audit: enumerate all file contents over GF(p),
    compute a user's observation (own cache + broadcast values, labels
    stripped) and the exact posterior over the other users' demands;
  * two explicit masking variants (subset keys, per-user one-time-pad
    unicast) audited the same way, with their memory/rate costs.
"""

from fractions import Fraction
from itertools import combinations, product
from math import comb, log2


# ---------------------------------------------------------------- geometry

def threshold(N, K):
    """Cache size from which the cut-set rate 1 - M/N is optimal."""
    return Fraction(N * (1 + (K - 1) * (N - 1)), 1 + K * (N - 1))


def cutset_rate(N, M):
    return 1 - Fraction(M) / N


def man_point(N, K, t):
    """MAN operating point with integer t = K*M/N in [0, K].

    M = t*N/K, R = K(1 - t/K)/(1 + t)  (worst case, distinct demands;
    capped by N distinct files when K > N is NOT applied here)."""
    M = Fraction(t * N, K)
    R = Fraction(K - t, 1 + t)
    return M, R


def man_envelope_rate(N, K, M):
    """Lower convex envelope (memory sharing) of MAN points at cache M."""
    M = Fraction(M)
    pts = [man_point(N, K, t) for t in range(K + 1)]
    if M <= pts[0][0]:
        return pts[0][1]
    if M >= pts[-1][0]:
        return pts[-1][1]
    for (m0, r0), (m1, r1) in zip(pts, pts[1:]):
        if m0 <= M <= m1:
            if m1 == m0:
                return min(r0, r1)
            w = (M - m0) / (m1 - m0)
            return r0 * (1 - w) + r1 * w
    raise AssertionError


def uncoded_rate(N, K, M):
    """Uncoded placement, separate delivery to each user."""
    return K * cutset_rate(N, M)


def man_cutset_cache(N, K):
    """Cache size where the MAN envelope first touches 1 - M/N.

    R_man(t) = (K-t)/(1+t) equals 1 - t/K iff t = K-1, i.e.
    M = N(K-1)/K.  Below that MAN is strictly above the cut-set bound,
    above it memory sharing between t=K-1 and t=K rides the bound."""
    return Fraction(N * (K - 1), K)


def privacy_premium(N, K):
    """Extra cache privacy costs at the cut-set frontier."""
    return threshold(N, K) - man_cutset_cache(N, K)


def convex_hull_rate(points, M):
    """Lower convex envelope of arbitrary (M, R) operating points."""
    pts = sorted(set(points))
    hull = []
    for p in pts:
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            # keep only clockwise (convex, decreasing slope magnitude) turns
            if (y2 - y1) * (p[0] - x2) <= (p[1] - y2) * (x2 - x1):
                hull.pop()
            else:
                break
        hull.append(p)
    M = Fraction(M)
    if M <= hull[0][0]:
        return hull[0][1]
    if M >= hull[-1][0]:
        return hull[-1][1]
    for (m0, r0), (m1, r1) in zip(hull, hull[1:]):
        if m0 <= M <= m1:
            w = (M - m0) / (m1 - m0)
            return r0 * (1 - w) + r1 * w
    raise AssertionError


# ------------------------------------------------------- MAN simulation

def subfiles(N, K, t):
    """All (file, subset) subfile ids; subset = users caching it, |S|=t."""
    return [(n, S) for n in range(N) for S in combinations(range(K), t)]


def man_cache(N, K, t, user):
    return [(n, S) for (n, S) in subfiles(N, K, t) if user in S]


def man_messages(N, K, t, demand):
    """Delivery messages: for each S, |S|=t+1, XOR of W_{d_k, S\\{k}}."""
    msgs = []
    for S in combinations(range(K), t + 1):
        terms = tuple((demand[k], tuple(x for x in S if x != k)) for k in S)
        msgs.append((S, terms))
    return msgs


def man_decode_ok(N, K, t, demand):
    """Symbolic check: every user can recover its whole file.

    User k needs W_{d_k, S} for all S not containing k; the message for
    S + {k} contains it plus terms W_{d_j, (S+{k})\\{j}} whose subsets
    all contain k, i.e. are in k's cache."""
    cache = {k: set(man_cache(N, K, t, k)) for k in range(K)}
    msgs = man_messages(N, K, t, demand)
    for k in range(K):
        for S in combinations(range(K), t):
            if k in S:
                continue
            need = (demand[k], S)
            ok = False
            for (T, terms) in msgs:
                if need in terms and all(
                        term in cache[k] for term in terms if term != need):
                    ok = True
                    break
            if not ok:
                return False
    return True


def man_rate_simulated(N, K, t):
    """Broadcast packets / packets per file, worst-case distinct demand."""
    demand = tuple(i % N for i in range(K))
    return Fraction(len(man_messages(N, K, t, demand)), comb(K, t))


# --------------------------------------------------------- privacy audit
# File contents: each subfile is one GF(p) symbol.  A user's observation
# is (own cache values in fixed order, broadcast values in fixed order)
# with all labels stripped -- the most favourable assumption for the
# scheme.  We enumerate every content assignment and every demand
# vector and compute the exact posterior over other users' demands.

def _contents(N, K, t, p):
    ids = subfiles(N, K, t)
    for vals in product(range(p), repeat=len(ids)):
        yield dict(zip(ids, vals))


def observation(N, K, t, p, content, demand, user, scheme="man",
                keys=None):
    """Observation of `user` under a scheme.

    scheme="man":    broadcast = MAN XOR messages (values only).
    scheme="subset": each message for S is masked by a key cached by
                     exactly the members of S (keys: dict S -> symbol).
    scheme="otp":    per-user one-time-pad unicast of missing subfiles:
                     broadcast = for each user, its missing subfiles
                     XOR its private pad symbols (keys: dict user ->
                     tuple of pads).  Rate/memory costed separately.
    """
    cache_vals = tuple(content[s] for s in man_cache(N, K, t, user))
    if scheme == "subset":
        # user knows the keys of subsets containing them: part of obs.
        cache_vals += tuple(keys[S] for S in combinations(range(K), t + 1)
                            if user in S)
    elif scheme == "otp":
        cache_vals += tuple(keys[user])  # own pads are known
    if scheme == "man":
        bcast = tuple(
            sum(content[term] for term in terms) % p
            for (_S, terms) in man_messages(N, K, t, demand))
    elif scheme == "subset":
        bcast = tuple(
            (sum(content[term] for term in terms) + keys[S]) % p
            for (S, terms) in man_messages(N, K, t, demand))
    elif scheme == "otp":
        vals = []
        for k in range(K):
            missing = [(demand[k], S)
                       for S in combinations(range(K), t) if k not in S]
            for i, s in enumerate(missing):
                vals.append((content[s] + keys[k][i]) % p)
        bcast = tuple(vals)
    else:
        raise ValueError(scheme)
    return cache_vals, bcast


def privacy_audit(N, K, t, p, user=0, scheme="man"):
    """Exact posterior statistics over other users' demands.

    Enumerates contents x demands x keys (keys uniform over GF(p)).
    Returns dict with:
      mean_posterior_entropy  bits, averaged over observations
      prior_entropy           bits (uniform other demands)
      frac_unique             P(posterior is a point mass)
      frac_support_full       P(every other-demand vector still possible)
      mean_support            mean posterior support size
      dist_depends            True iff observation distribution differs
                              across some pair of other-demand vectors
                              (perfect privacy <=> False)
    """
    others = [k for k in range(K) if k != user]
    own_demand = 0
    # key space
    if scheme == "subset":
        subsets = list(combinations(range(K), t + 1))
        key_space = [dict(zip(subsets, vals))
                     for vals in product(range(p), repeat=len(subsets))]
    elif scheme == "otp":
        n_missing = comb(K - 1, t)
        key_space = [{k: vals[k * n_missing:(k + 1) * n_missing]
                      for k in range(K)}
                     for vals in product(range(p), repeat=K * n_missing)]
    else:
        key_space = [None]

    # counts[other_demand][observation] = number of (content, key) pairs
    counts = {}
    for other in product(range(N), repeat=len(others)):
        demand = [None] * K
        demand[user] = own_demand
        for k, d in zip(others, other):
            demand[k] = d
        demand = tuple(demand)
        c = {}
        for content in _contents(N, K, t, p):
            for keys in key_space:
                obs = observation(N, K, t, p, content, demand, user,
                                  scheme, keys)
                c[obs] = c.get(obs, 0) + 1
        counts[other] = c

    dist_depends = len({tuple(sorted(c.items()))
                        for c in counts.values()}) > 1

    # posterior over other demands given observation (uniform priors)
    obs_totals = {}
    for other, c in counts.items():
        for obs, n in c.items():
            obs_totals[obs] = obs_totals.get(obs, 0) + n
    grand = sum(obs_totals.values())
    mean_ent = 0.0
    frac_unique = Fraction(0)
    frac_full = Fraction(0)
    mean_support = Fraction(0)
    n_other = len(counts)
    for obs, tot in obs_totals.items():
        w = Fraction(tot, grand)
        support = [o for o in counts if counts[o].get(obs)]
        mean_support += w * len(support)
        if len(support) == 1:
            frac_unique += w
        if len(support) == n_other:
            frac_full += w
        ent = 0.0
        for o in support:
            q = counts[o][obs] / tot
            ent -= q * log2(q)
        mean_ent += float(w) * ent
    return {
        "mean_posterior_entropy": mean_ent,
        "prior_entropy": log2(n_other),
        "frac_unique": frac_unique,
        "frac_support_full": frac_full,
        "mean_support": mean_support,
        "dist_depends": dist_depends,
    }


def scheme_costs(N, K, t):
    """(M, R) of the explicit schemes at MAN layer t, N=K packet units.

    man:    M = t*N/K, R = (K-t)/(t+1).
    subset: extra one key packet per (t+1)-subset, cached by its
            members: each user stores C(K-1, t) key packets of size
            1/C(K, t) file -> extra M = C(K-1,t)/C(K,t) = (K-t)/K.
            Broadcast unchanged.  (Privacy: outsiders only.)
    otp:    pads for missing subfiles cached privately: each user
            stores C(K-1, t) pad packets -> same extra M = (K-t)/K,
            but delivery is unicast: R = K * C(K-1,t)/C(K,t) = K-t.
            (Perfect privacy in the audit model.)
    """
    M = Fraction(t * N, K)
    extra = Fraction(K - t, K)
    return {
        "man": (M, Fraction(K - t, t + 1)),
        "subset": (M + extra, Fraction(K - t, t + 1)),
        "otp": (M + extra, Fraction(K - t)),
    }


def candidate_count_distribution(N, p):
    """Decoding ambiguity of MAN/subset delivery without demand labels.

    User 0 must recover W_{d0,{1}} from msg = W_{d0,{1}} + W_{d1,{0}}
    (t=1).  Candidates are msg - W_{x,{0}} for x in files; the number
    of distinct candidates equals the number of distinct values among
    the N cached symbols W_{x,{0}}, uniform over GF(p)^N.  Returns
    {distinct_count: Fraction probability} by exact enumeration."""
    from collections import Counter
    c = Counter()
    for vals in product(range(p), repeat=N):
        c[len(set(vals))] += 1
    total = p ** N
    return {k: Fraction(v, total) for k, v in sorted(c.items())}


def gf_rank(rows, p):
    """Rank of a matrix over GF(p), exact Gaussian elimination."""
    mat = [[x % p for x in row] for row in rows]
    rank = 0
    ncols = len(mat[0]) if mat else 0
    for col in range(ncols):
        piv = next((r for r in range(rank, len(mat)) if mat[r][col] % p),
                   None)
        if piv is None:
            continue
        mat[rank], mat[piv] = mat[piv], mat[rank]
        inv = pow(mat[rank][col], -1, p)
        mat[rank] = [(x * inv) % p for x in mat[rank]]
        for r in range(len(mat)):
            if r != rank and mat[r][col] % p:
                f = mat[r][col]
                mat[r] = [(a - f * b) % p for a, b in zip(mat[r], mat[rank])]
        rank += 1
    return rank


def oblivious_decode_ok(N, K, t, p=5):
    """Demand-oblivious coded delivery: per file, broadcast C(K-1,t)
    Vandermonde combinations of its C(K,t) subfiles (coefficients
    public, demand-independent).  A user demanding that file holds
    C(K-1,t-1) of its subfiles; check cache rows + broadcast rows span
    the full subfile space for every user/file."""
    subs = list(combinations(range(K), t))
    n_bcast = comb(K - 1, t)
    # Vandermonde rows: coeff of subfile j in broadcast i is (j+1)^i
    bcast_rows = [[pow(j + 1, i, p) for j in range(len(subs))]
                  for i in range(n_bcast)]
    for user in range(K):
        cache_rows = []
        for j, S in enumerate(subs):
            if user in S:
                row = [0] * len(subs)
                row[j] = 1
                cache_rows.append(row)
        if gf_rank(cache_rows + bcast_rows, p) != len(subs):
            return False
    return True


def oblivious_cost(N, K, t):
    """(M, R): MAN placement, demand-oblivious per-file coded delivery.
    R = N*C(K-1,t)/C(K,t) = N(K-t)/K packets per file-size unit."""
    return Fraction(t * N, K), Fraction(N * (K - t), K)


def distinct_demand_stats(N, K, probs):
    """Exact distribution of #distinct demanded files and MAN rate if
    the server exploits repeats (rate = C(K,t+1)/C(K,t) scaled by
    distinct/K in the usual MAN delivery for t=1: messages only for
    pairs with distinct demands... here: exact count of unordered user
    pairs demanding different files, the t=1 message count)."""
    from collections import Counter
    dist = Counter()
    pair_msgs = Counter()
    for demand in product(range(N), repeat=K):
        w = Fraction(1)
        for d in demand:
            w *= probs[d]
        dist[len(set(demand))] += w
        msgs = sum(1 for a, b in combinations(range(K), 2)
                   if demand[a] != demand[b])
        pair_msgs[msgs] += w
    return dist, pair_msgs
