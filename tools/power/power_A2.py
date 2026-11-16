"""Planning power for the revised Proposal A (4 Nov feedback): Study 2 (SketchyScene scene graphs) and
Study 3 (online request study). Planning estimates under stated assumptions, not results.

Study 2: paired binary outcomes per edit, exact two-sided McNemar (same model as power_A.py):
  n edits, gain delta, discordance d = P(outcomes differ between two inputs).
  Interaction (RQ3): per edit D = Y_C2 - Y_C1 in {-1, 0, 1}; P(D=1) = (d+delta)/2, P(D=-1) = (d-delta)/2.
  Two independent strata (repeated-anchor vs unique-anchor edits); Welch t-test on mean D between strata.
Study 3: P people x R requests; each request is run under two inputs (paired within request).
  logit P(success) = a + u_i + w_ij (+ b under the treatment input); u_i ~ N(0, su), w_ij ~ N(0, sw).
  a, b calibrated so population-average success is p0 and p0 + delta. Test: one-sample t on per-person
  mean differences across the R requests.
Failure controls: delta = 0 (or equal stratum gains) must give rejection rates near alpha.
Usage: python3 -I power_A2.py"""
import numpy as np
from scipy import stats
from scipy.special import expit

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

rng = np.random.default_rng(20261104)

def interaction_power(n1, n2, d, delta1, delta2, alpha=0.05, sims=20000):
    p1 = np.array([(d - delta1) / 2, 1 - d, (d + delta1) / 2])
    p2 = np.array([(d - delta2) / 2, 1 - d, (d + delta2) / 2])
    vals = np.array([-1, 0, 1])
    rej = 0
    for _ in range(sims):
        x = vals[rng.choice(3, n1, p=p1)]; y = vals[rng.choice(3, n2, p=p2)]
        if stats.ttest_ind(x, y, equal_var=False).pvalue < alpha: rej += 1
    return rej / sims

def calibrate(p0, delta, s, n=400_000):
    z = rng.standard_normal(n) * s
    lo, hi = -6.0, 6.0
    for _ in range(60):
        a = (lo + hi) / 2
        if expit(a + z).mean() < p0: lo = a
        else: hi = a
    lo, hi = -6.0, 6.0
    for _ in range(60):
        b = (lo + hi) / 2
        if expit(a + z + b).mean() - expit(a + z).mean() < delta: lo = b
        else: hi = b
    return a, (b if delta else 0.0)

def study3_power(people, reqs, p0, delta, su=1.0, sw=1.0, sims=4000, alpha=0.05):
    a, b = calibrate(p0, delta, np.hypot(su, sw))
    rej = 0
    for _ in range(sims):
        u = rng.normal(0, su, (people, 1)); w = rng.normal(0, sw, (people, reqs))
        y0 = rng.random((people, reqs)) < expit(a + u + w)
        y1 = rng.random((people, reqs)) < expit(a + u + w + b)
        dif = (y1.astype(float) - y0).mean(axis=1)
        if np.allclose(dif, dif[0]): continue
        if stats.ttest_1samp(dif, 0.0).pvalue < alpha: rej += 1
    return rej / sims

print('Study 2: exact McNemar power (planning); n = edits, delta = gain, d = discordance')
print('all edits: n=400, alpha=.025 (Holm first step)')
for delta in (0.08, 0.10):
    for d in (0.25, 0.30, 0.40):
        print(f'  S2all delta={delta:.2f} d={d:.2f} power={mcnemar_power(400, delta, d, 0.025):.3f}')
print(f'  size check (delta=0, d=0.30): {mcnemar_power(400, 0.0, 0.30, 0.025):.3f}')
print('repeated-anchor stratum: n=200, alpha=.05')
for delta in (0.15, 0.20):
    for d in (0.30, 0.40):
        print(f'  S2rep delta={delta:.2f} d={d:.2f} power={mcnemar_power(200, delta, d, 0.05):.3f}')
print('RQ3 interaction: C2-C1 gain, repeated (200) vs unique (200) anchors, Welch t on D, alpha=.05')
for gap in (0.15, 0.20):
    for d in (0.30, 0.40):
        print(f'  S2int gap={gap:.2f} d={d:.2f} power={interaction_power(200, 200, d, gap, 0.0):.3f}')
print(f'  size check (equal gains 0.05, d=0.30): {interaction_power(200, 200, 0.30, 0.05, 0.05):.3f}')

print('\nStudy 3: request-study power (simulation; su=1.0, sw=1.0, p0=0.6, 20 requests per person, alpha=.05)')
print('people  size(delta=0)  +0.10   +0.15')
for people in (12, 16, 24):
    row = [study3_power(people, 20, 0.6, dl) for dl in (0.0, 0.10, 0.15)]
    print(f'  S3 people={people:2d}  {row[0]:.3f}  {row[1]:.3f}  {row[2]:.3f}')
