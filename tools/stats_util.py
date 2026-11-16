"""Small exact statistics in pure Python (no SciPy), used by pilot_decision.py and analyze_study1.py.

Added 14 Nov 2026. Each function was cross-checked against SciPy 1.18.1 in the Claude workspace (values are
pinned in harness/tests/test_analysis.py). Nothing here depends on run outputs.

- binom_sf(k, n, p):          P(X >= k), X ~ Binomial(n, p)
- mcnemar_exact(b, c):        two-sided exact McNemar p (binomial test of b vs c at p = 0.5)
- clopper_pearson(k, n):      exact (1 - alpha) CI for a proportion
- holm(pvals):                Holm step-down adjusted p-values (same order as given)
- poisson_binomial_sf(ps, k): P(S >= k), S = sum of independent Bernoulli(p_i)
- cluster_bootstrap(...):     percentile CI, resampling clusters (houses) with replacement
- signflip_test(...):         two-sided cluster sign-flip permutation test of a paired difference
"""
import math
import random


def _log_pmf(k, n, p):
    if p <= 0.0:
        return 0.0 if k == 0 else -math.inf
    if p >= 1.0:
        return 0.0 if k == n else -math.inf
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
            + k * math.log(p) + (n - k) * math.log1p(-p))


def binom_sf(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p)."""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    return min(1.0, sum(math.exp(_log_pmf(i, n, p)) for i in range(k, n + 1)))


def binom_cdf(k, n, p):
    """P(X <= k)."""
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    return min(1.0, sum(math.exp(_log_pmf(i, n, p)) for i in range(0, k + 1)))


def mcnemar_exact(b, c):
    """Two-sided exact McNemar test: b and c are the two discordant counts. Exact integer arithmetic."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1))
    return min(1.0, 2 * tail / 2 ** n)


def clopper_pearson(k, n, alpha=0.05):
    """Exact (Clopper-Pearson) two-sided CI for k successes in n trials, by bisection."""
    if n == 0:
        return (0.0, 1.0)

    def solve(f, target):                     # f increasing in p on [0, 1]
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if f(mid) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    low = 0.0 if k == 0 else solve(lambda p: binom_sf(k, n, p), alpha / 2)
    high = 1.0 if k == n else solve(lambda p: 1 - binom_cdf(k, n, p), 1 - alpha / 2)
    return (low, high)


def holm(pvals):
    """Holm-adjusted p-values, returned in the input order."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvals[i]))
        adj[i] = running
    return adj


def poisson_binomial_sf(ps, k):
    """P(S >= k) where S is a sum of independent Bernoulli(p_i). Exact dynamic programme."""
    dist = [1.0]
    for p in ps:
        new = [0.0] * (len(dist) + 1)
        for i, q in enumerate(dist):
            new[i] += q * (1 - p)
            new[i + 1] += q * p
        dist = new
    return min(1.0, sum(dist[max(k, 0):]))


def cluster_bootstrap(clusters, stat, B=10000, seed=20261114, alpha=0.05):
    """Percentile CI for stat(summed tuple), resampling clusters with replacement.

    clusters: list of equal-length tuples of per-cluster sums, e.g. (sum of paired differences, n items).
    stat: function of the element-wise sum of the resampled tuples; may return None (skipped).
    Returns (estimate, low, high, B_used)."""
    if not clusters:
        return (None, None, None, 0)
    width = len(clusters[0])
    est = stat(tuple(sum(c[j] for c in clusters) for j in range(width)))
    rng = random.Random(seed)
    m = len(clusters)
    vals = []
    for _ in range(B):
        tot = [0.0] * width
        for _ in range(m):
            c = clusters[rng.randrange(m)]
            for j in range(width):
                tot[j] += c[j]
        v = stat(tuple(tot))
        if v is not None:
            vals.append(v)
    if not vals:
        return (est, None, None, 0)
    vals.sort()
    lo = vals[int(math.floor((alpha / 2) * (len(vals) - 1)))]
    hi = vals[int(math.ceil((1 - alpha / 2) * (len(vals) - 1)))]
    return (est, lo, hi, len(vals))


def signflip_test(cluster_sums, R=20000, seed=20261114):
    """Two-sided sign-flip permutation p for H0: the paired difference is symmetric about 0 within clusters.

    cluster_sums: per-cluster sums of the paired differences (e.g. per house, Q minus reference).
    The statistic is the total; p = (1 + #{|T*| >= |T|}) / (R + 1)."""
    t = sum(cluster_sums)
    if all(abs(d) < 1e-12 for d in cluster_sums):
        return 1.0
    rng = random.Random(seed)
    hits = 0
    for _ in range(R):
        s = sum(d if rng.random() < 0.5 else -d for d in cluster_sums)
        if abs(s) >= abs(t) - 1e-12:
            hits += 1
    return (1 + hits) / (R + 1)
