"""Planning power for the final Proposal A design (planning estimates, not results).

Study 1 (offline): paired binary outcomes per edit, exact two-sided McNemar test.
  Each edit has outcomes (Y_a, Y_b) under two inputs. Parameters: n edits, gain delta = P(Y_b=1) - P(Y_a=1),
  discordance d = P(Y_a != Y_b). Then P(a only) = (d - delta)/2, P(b only) = (d + delta)/2.
  Power is computed exactly: m ~ Binomial(n, d) discordant pairs; given m, the 'b only' count ~ Binomial(m, (d+delta)/(2d));
  reject when the exact two-sided binomial test (p = 0.5) gives p < alpha.
  Check: reproduces the 28 Oct figure (n = 300, delta = 0.10, d = 0.25-0.40 -> 76-93% at alpha .05).
Study 2 (user study): N participants x k trials per condition, binary first-attempt success.
  logit P(success) = a + u_i + cond * (b + v_i), u_i ~ N(0, su), v_i ~ N(0, sb); a, b calibrated so the
  population-average rates are p0 and p0 + delta. Test: paired t on per-participant success-rate differences.
Failure controls: delta = 0 must give size <= alpha (exact) or ~alpha (simulation).
Usage: python3 -I power_A.py"""
import numpy as np
from scipy import stats
from scipy.special import expit

def mcnemar_power(n, delta, d, alpha):
    """Exact power of the two-sided exact McNemar test."""
    if d <= 0 or delta > d: return float('nan')
    q = (d + delta) / (2 * d)                     # P('b only' | discordant)
    pm = stats.binom.pmf(np.arange(n + 1), n, d)  # P(m discordant pairs)
    power = 0.0
    for m in range(1, n + 1):
        if pm[m] < 1e-15: continue
        ks = np.arange(m + 1)
        # exact two-sided p-value for each possible count k (binomial, p = 0.5)
        pv = np.array([stats.binomtest(int(k), m, 0.5).pvalue for k in ks])
        power += pm[m] * stats.binom.pmf(ks[pv < alpha], m, q).sum()
    return power

print('Study 1: exact McNemar power (planning). n = edits, delta = gain, d = share of edits whose outcome differs')
print('check vs 28 Oct figure: n=300, alpha=.05')
for d in (0.25, 0.30, 0.40):
    print(f'  d={d:.2f} delta=0.10 power={mcnemar_power(300, 0.10, d, 0.05):.3f}   size(delta=0)={mcnemar_power(300, 0.0, d, 0.05):.3f}')
print('final design: n=360 edits (all edits), alpha=.025 (Holm, first of two primary tests)')
for delta in (0.08, 0.10):
    for d in (0.25, 0.30, 0.40):
        print(f'  delta={delta:.2f} d={d:.2f} power={mcnemar_power(360, delta, d, 0.025):.3f}')
print(f'  size check (delta=0, d=0.30, alpha=.025): {mcnemar_power(360, 0.0, 0.30, 0.025):.3f}')
print('two-anchor stratum only: n=60 edits, alpha=.05 (exploratory)')
for delta in (0.15, 0.20):
    for d in (0.30, 0.40):
        print(f'  delta={delta:.2f} d={d:.2f} power={mcnemar_power(60, delta, d, 0.05):.3f}')

rng = np.random.default_rng(20261103)
def calibrate(p0, delta, su, sb, n=400_000):
    z1, z2 = rng.standard_normal(n), rng.standard_normal(n)
    lo, hi = -6.0, 6.0
    for _ in range(60):
        a = (lo + hi) / 2
        if expit(a + su * z1).mean() < p0: lo = a
        else: hi = a
    if delta == 0: return a, 0.0
    lo, hi = -6.0, 6.0
    for _ in range(60):
        b = (lo + hi) / 2
        if expit(a + su * z1 + b + sb * z2).mean() - expit(a + su * z1).mean() < delta: lo = b
        else: hi = b
    return a, b

def study2_power(npart, k, p0, delta, su=1.0, sb=0.5, sims=4000, alpha=0.05):
    a, b = calibrate(p0, delta, su, sb)
    rej = 0
    for _ in range(sims):
        u = rng.normal(0, su, npart); v = rng.normal(b, sb if delta else 0.0, npart)
        y0 = rng.binomial(k, expit(a + u)) / k
        y1 = rng.binomial(k, expit(a + u + v)) / k
        dif = y1 - y0
        if np.allclose(dif, dif[0]): continue
        if stats.ttest_1samp(dif, 0.0).pvalue < alpha: rej += 1
    return rej / sims

print('\nStudy 2: user-study power (simulation; paired t on per-person differences; su=1.0, sb=0.5; alpha=.05)')
print('people  trials/cond  p0    size(delta=0)  +0.15   +0.20')
for p0 in (0.6,):
    for npart in (8, 16, 24, 32):
        for k in (5,):
            row = [study2_power(npart, k, p0, dl) for dl in (0.0, 0.15, 0.20)]
            print(f'{npart:6d}  {k:11d}  {p0:.2f}  {row[0]:13.3f}  {row[1]:.3f}   {row[2]:.3f}')
