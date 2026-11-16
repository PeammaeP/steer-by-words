"""Planning power for the precision ablation (planning estimates under stated assumptions, NOT results).

A. Main effect of precision within one input (e.g. C0 at Q8_0 vs Q4_K_M), paired by edit:
   exact two-sided McNemar (same function as final/power_A.py). n edits, drop delta, discordance d
   (share of edits whose outcome flips between precisions). d values bracket the instance-level
   divergence reported for W4 vs full precision on Qwen2.5-VL (DR ~10-13%, Sun et al. 2025) and wider.
B. Interaction (does the names gain C1-C0 differ between precisions?), paired by edit:
   logit P(success) = a + u_i + b_name*C1 + b_prec*Q4 + b_int*C1*Q4, u_i ~ N(0, s_u) (edit difficulty).
   Per edit DD_i = (Y[C1,Q8]-Y[C0,Q8]) - (Y[C1,Q4]-Y[C0,Q4]); test: one-sample t on DD (two-sided).
   Parameters are set on the probability scale: base success p0 (C0,Q8), names gain g at Q8, gain at Q4
   = g - dg. Failure control: dg = 0 must reject at about alpha.
Usage: python3 -I power_precision.py"""
import numpy as np
from scipy import stats
from scipy.special import expit, logit

def mcnemar_power(n, delta, d, alpha):
    if d <= 0 or delta > d: return float('nan')
    q = (d + delta) / (2 * d)
    pm = stats.binom.pmf(np.arange(n + 1), n, d)
    power = 0.0
    for m in range(1, n + 1):
        if pm[m] < 1e-15: continue
        ks = np.arange(m + 1)
        pv = np.array([stats.binomtest(int(k), m, 0.5).pvalue for k in ks])
        power += pm[m] * stats.binom.pmf(ks[pv < alpha], m, q).sum()
    return power

print('A. precision main effect, exact McNemar, n = 360 edits, alpha = .05')
for d in (0.10, 0.15, 0.20):
    row = [f'd={d:.2f}']
    for delta in (0.0, 0.02, 0.05, 0.08):
        row.append(f'delta={delta:.2f}: {mcnemar_power(360, delta, d, 0.05):.2f}')
    print('  ' + ' | '.join(row))

rng = np.random.default_rng(20261113)
def interaction_power(n, p0, g, dg, prec_drop, s_u, alpha=0.05, sims=4000):
    # calibrate fixed effects on the logit scale at u = 0 (approximation; marginal rates shift slightly with s_u)
    a = logit(p0)
    b_name = logit(p0 + g) - a
    b_prec = logit(max(1e-3, p0 - prec_drop)) - a
    b_int = logit(max(1e-3, min(1 - 1e-3, p0 - prec_drop + g - dg))) - a - b_name - b_prec
    rej = 0
    for _ in range(sims):
        u = rng.normal(0, s_u, n)
        y = {}
        for c in (0, 1):
            for q in (0, 1):
                p = expit(a + u + b_name * c + b_prec * q + b_int * c * q)
                y[c, q] = rng.random(n) < p
        dd = (y[1, 0].astype(int) - y[0, 0]) - (y[1, 1].astype(int) - y[0, 1])
        if dd.std() == 0: continue
        if stats.ttest_1samp(dd, 0).pvalue < alpha: rej += 1
    return rej / sims

print('B. names-gain x precision interaction, n = 360, alpha = .05, p0 = .35, names gain g = .15 at Q8_0, precision drop .03')
for s_u in (1.0, 2.0):
    row = [f's_u={s_u}']
    for dg in (0.0, 0.05, 0.10):
        row.append(f'gain shrinks by {dg:.2f}: {interaction_power(360, 0.35, 0.15, dg, 0.03, s_u):.2f}')
    print('  ' + ' | '.join(row))
