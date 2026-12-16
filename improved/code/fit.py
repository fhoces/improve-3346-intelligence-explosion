"""Fit the research production function of appendix F (Imas and Garicano 2026) to the digitized AECI scores.

a(t) = a_ref + (1/beta) ln( exp(beta (a0 - a_ref)) + alpha beta Z(t) ),  Z(t) = int_t0^t e^{d 1{s>t*}} X_s^lambda ds
phi = 1 - beta / kappa, kappa = ln 2 / 5, a_ref = 125. Nonlinear least squares over (a0, ln alpha, beta[, d]),
multistart. Writes out/table_f1.csv, out/extra.csv and out/fit_log.txt. Run from the working folder:
python3 code/fit.py [--boot N]
"""
import sys
import datetime as dt
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
sys.path.insert(0, 'code')
from inputs import DAYS, IDX, T0, TB, YEAR, RD, TECH, compute_proxy

KAPPA = np.log(2) / 5
AREF = 125.0
D = dt.date
log = open('out/fit_log.txt', 'w')


def say(*a):
    s = ' '.join(str(x) for x in a)
    print(s)
    log.write(s + '\n')


pts = pd.read_csv('inputs/aeci_points.csv', parse_dates=['date'])
F = pts[pts['fill'] == 'filled'].sort_values('date').reset_index(drop=True)
assert len(F) == 16
F['day'] = F['date'].dt.date
F['t'] = [(d - T0).days / YEAR for d in F['day']]
early = F['day'] <= TB
say('frontier points: %d, before break %d, after %d' % (len(F), early.sum(), (~early).sum()))

# ---------- gate D3: METR's two-line trend with the hinge at 7 October 2025
tb = (TB - T0).days / YEAR


def hinge(t, y):
    Xm = np.column_stack([np.ones_like(t), t - tb, np.maximum(t - tb, 0)])
    c = np.linalg.lstsq(Xm, y, rcond=None)[0]
    return c[1], c[1] + c[2], c[0]


s1, s2, h = hinge(F['t'].values, F['score'].values)
say('D3 hinge OLS: slope before %.2f (15.37), after %.2f (29.30), value at hinge %.1f (149.7), ratio %.3f (1.91)' % (s1, s2, h, s2 / s1))
for nm, target in (('Claude 3 Opus', 124.7), ('Mythos Preview Early', 162.3), ('Model 4', 178.6)):
    say('D2 %s: %.2f (%.1f)' % (nm, F.loc[F['name'] == nm, 'score'].iloc[0], target))

# ---------- inputs (annual rates on each day), normalized to one at t0
i0 = IDX[T0]
lag = 183


def series(kind):
    if kind == 'rd':
        x = RD
    elif kind == 'rd_lag':
        x = np.full(len(DAYS), np.nan)
        x[lag:] = RD[:-lag]
    elif kind == 'tech':
        x = TECH
    elif kind.startswith('comp'):
        scale = float(kind.split(':')[1]) if ':' in kind else 1.0
        C = compute_proxy(scale)
        x = np.sqrt(C / C[i0]) * np.sqrt(TECH / TECH[i0])
        return x
    return x / x[i0]


def zpath(x, lam, d=0.0):
    """Cumulative integral from t0 of e^{d 1{s>t*}} x^lam, in years, at the start of each day."""
    v = x[i0:] ** lam
    after = np.array([dd > TB for dd in DAYS[i0:]])
    v = v * np.where(after, np.exp(d), 1.0)
    z = np.concatenate([[0.0], np.cumsum(v)[:-1]]) / YEAR
    return z


obs_idx = np.array([IDX[d] - i0 for d in F['day']])


def predict(p, x, lam, brk, idx=obs_idx):
    a0, lna, beta = p[:3]
    d = p[3] if brk else 0.0
    Z = zpath(x, lam, d)[idx]
    return AREF + np.log(np.exp(beta * (a0 - AREF)) + np.exp(lna) * beta * Z) / beta


def fit(x, lam, y, idx, brk=False, starts=None):
    best = None
    grid = starts or [(a0, la, b, dd) for a0 in (118, 124, 130) for la in (np.log(5), np.log(15), np.log(40))
                      for b in (0.005, 0.02, 0.05, 0.1) for dd in ((0.0, 0.4, 0.8) if brk else (0.0,))]
    lo = [80, -10, 1e-5] + ([-3] if brk else [])
    hi = [200, 10, 1.0] + ([3] if brk else [])
    for g in grid:
        p0 = list(g[:3]) + ([g[3]] if brk else [])
        try:
            r = least_squares(lambda p: predict(p, x, lam, brk, idx) - y, p0, bounds=(lo, hi), x_scale='jac')
        except Exception:
            continue
        if best is None or r.cost < best.cost - 1e-12:
            best = r
    return best


def accel(p, x, lam, brk=False):
    yhat = predict(p, x, lam, brk)
    s1, s2, _ = hinge(F['t'].values, yhat)
    return s2 / s1


y = F['score'].values
SPECS = [('R&D, lambda = 1', 'rd', 1.0, 0.0467, 0.66, '0.63-0.70', 1.85),
         ('R&D, lambda = 0.75', 'rd', 0.75, 0.0302, 0.78, '0.74-0.82', 1.84),
         ('R&D six months earlier, lambda = 0.75', 'rd_lag', 0.75, 0.0246, 0.82, '0.77-0.87', 1.78),
         ('Computing and labor, lambda = 1', 'comp', 1.0, 0.0352, 0.75, '0.70-0.79', 1.82),
         ('Computing and labor, lambda = 0.75', 'comp', 0.75, 0.0216, 0.84, '0.81-0.88', 1.81),
         ('Computing and labor, lambda = 0.50', 'comp', 0.5, 0.0079, 0.94, '0.90-0.99', 1.81),
         ('Technical workforce, lambda = 0.75', 'tech', 0.75, 0.0125, 0.91, '0.86-0.96', 1.81)]
rows = []
fits = {}
for name, kind, lam, b_pub, phi_pub, ci_pub, acc_pub in SPECS:
    x = series(kind)
    r = fit(x, lam, y, obs_idx)
    a0, lna, beta = r.x
    phi = 1 - beta / KAPPA
    acc = accel(r.x, x, lam)
    rmse = np.sqrt(np.mean(r.fun ** 2))
    stock = ''
    if kind == 'rd' and lam == 1.0:
        # starting stock in dollars implied by a0: exp(beta(a0-aref))/(alpha beta) years at the t0 rate
        S0 = np.exp(beta * (a0 - AREF)) / (np.exp(lna) * beta) * RD[i0] / 1e3
        jan_feb = np.sum(RD[IDX[D(2024, 1, 1)]:i0]) / YEAR / 1e3
        stock = 'stock at t0 %.2f bn, of which before 2024 %.2f bn' % (S0, S0 - jan_feb)
    fits[(kind, lam)] = r.x
    rows.append(dict(spec=name, beta=round(beta, 4), beta_published=b_pub, phi=round(phi, 3), phi_published=phi_pub,
                     ci_published=ci_pub, accel=round(acc, 2), accel_published=acc_pub, a0=round(a0, 2),
                     alpha=round(np.exp(lna), 3), rmse=round(rmse, 2)))
    say('%-40s beta %.4f (%.4f)  phi %.3f (%.2f)  accel %.2f (%.2f)  a0 %.2f rmse %.2f %s' %
        (name, beta, b_pub, phi, phi_pub, acc, acc_pub, a0, rmse, stock))
pd.DataFrame(rows).to_csv('out/table_f1.csv', index=False)

# ---------- extra checks: six earlier points (Table F2), ten later points (F8), break model (Table F3)
extra = []
xr = series('rd')
e_idx = obs_idx[early.values]
r6 = fit(xr, 1.0, y[early.values], e_idx)
pred_actual = predict(r6.x, xr, 1.0, False, np.array([obs_idx[-1]]))[0]
# earlier input growth continued: X after the break grows at its log-linear rate over t0 to the break
j = IDX[TB] - i0
tt = np.arange(j + 1) / YEAR
g = np.polyfit(tt, np.log(xr[i0:i0 + j + 1]), 1)[0]
xc = xr.copy()
for k in range(IDX[TB] + 1, len(DAYS)):
    xc[k] = xr[IDX[TB]] * np.exp(g * (k - IDX[TB]) / YEAR)
pred_cont = predict(r6.x, xc, 1.0, False, np.array([obs_idx[-1]]))[0]
say('F2 six earlier points, R&D lambda 1: beta %.4f (about 0.064); Model 4 predicted %.1f with actual inputs (171.6), %.1f with earlier growth continued (163.7); observed %.1f (178.6)'
    % (r6.x[2], pred_actual, pred_cont, y[-1]))
extra += [('F2 beta, six earlier points, R&D lambda 1', round(r6.x[2], 4), 0.064),
          ('F2 Model 4 prediction, actual inputs', round(pred_actual, 1), 171.6),
          ('F2 Model 4 prediction, earlier growth continued', round(pred_cont, 1), 163.7)]
late = ~early.values
r10 = fit(xr, 1.0, y[late], obs_idx[late])
say('F8 ten later points, R&D lambda 1: beta %.4f (0.062)' % r10.x[2])
extra.append(('F8 beta, ten later points, R&D lambda 1', round(r10.x[2], 4), 0.062))
for kind, lam, mult_pub in (('rd', 1.0, 1.4), ('rd', 0.75, 1.6), ('comp', 0.75, 2.0), ('tech', 0.75, 2.3)):
    x = series(kind)
    rb = fit(x, lam, y, obs_idx, brk=True)
    r0 = fit(x, lam, y, obs_idx)
    n, k = 16, 4
    Fst = ((2 * r0.cost) - (2 * rb.cost)) / ((2 * rb.cost) / (n - k))
    from scipy.stats import f as fdist
    pv = 1 - fdist.cdf(Fst, 1, n - k)
    say('F3 break model %s lambda %.2f: multiplier %.2f (%.1f), beta %.4f, F-test p %.3f' % (kind, lam, np.exp(rb.x[3]), mult_pub, rb.x[2], pv))
    extra.append(('F3 multiplier, %s lambda %.2f' % (kind, lam), round(np.exp(rb.x[3]), 2), mult_pub))
    if kind == 'rd' and lam == 1.0:
        extra.append(('F8 break-model beta, R&D lambda 1', round(rb.x[2], 4), 0.057))
pd.DataFrame(extra, columns=['check', 'ours', 'published']).to_csv('out/extra.csv', index=False)

# ---------- wild bootstrap (Rademacher), secondary
nb = int(sys.argv[sys.argv.index('--boot') + 1]) if '--boot' in sys.argv else 0
if nb:
    rng = np.random.default_rng(20261216)
    bout = []
    for kind, lam in (('rd', 1.0), ('comp', 0.75)):
        x = series(kind)
        p = fits[(kind, lam)]
        yhat = predict(p, x, lam, False)
        res = y - yhat
        phis = []
        for _ in range(nb):
            yb = yhat + res * rng.choice([-1.0, 1.0], size=len(y))
            rb = least_squares(lambda q: predict(q, x, lam, False) - yb, p, bounds=([80, -10, 1e-5], [200, 10, 1.0]), x_scale='jac')
            phis.append(1 - rb.x[2] / KAPPA)
        lo, hi = np.percentile(phis, [2.5, 97.5])
        say('wild bootstrap %s lambda %.2f, %d draws: phi 95%% interval %.2f-%.2f' % (kind, lam, nb, lo, hi))
        bout.append((kind, lam, nb, round(lo, 3), round(hi, 3)))
    pd.DataFrame(bout, columns=['input', 'lambda', 'draws', 'phi_lo', 'phi_hi']).to_csv('out/bootstrap.csv', index=False)
log.close()
