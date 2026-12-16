"""Daily input series for the fits: R&D spending (Appendix A, as printed), technical employment (Appendix B anchors),
and the computing proxy of the composite (Appendix F2), each as an annual rate on every calendar day.
Imported by fit.py; run alone it prints the input gates S1 and S2."""
import datetime as dt
import json
import numpy as np

D = dt.date
T0 = D(2024, 2, 29)          # first observation (Claude 3 Opus) and normalization date, appendix F2
TB = D(2025, 10, 7)          # change in slope, appendix A
YEAR = 365.25

# Appendix A table (millions of dollars), S-1 Note 8 as printed by the authors
RD_PERIODS = [(D(2023, 1, 1), D(2023, 12, 31), 422), (D(2024, 1, 1), D(2024, 12, 31), 2275),
              (D(2025, 1, 1), D(2025, 6, 30), 1850), (D(2025, 7, 1), D(2025, 9, 30), 1744),
              (D(2025, 10, 1), D(2025, 12, 31), 2744), (D(2026, 1, 1), D(2026, 6, 30), 9741),
              (D(2026, 7, 1), D(2026, 9, 30), 9499)]

START, END = D(2023, 1, 1), D(2026, 9, 30)
DAYS = [START + dt.timedelta(i) for i in range((END - START).days + 1)]
IDX = {d: i for i, d in enumerate(DAYS)}


def period_rate(periods):
    """Annual rate on each day: amount spread uniformly over the days of its period, times 365.25."""
    r = np.full(len(DAYS), np.nan)
    for a, b, amt in periods:
        n = (b - a).days + 1
        for k in range(n):
            r[IDX[a + dt.timedelta(k)]] = amt / n * YEAR
    return r


RD = period_rate(RD_PERIODS)            # millions of dollars a year

# Appendix B: total employment anchors, constant proportional growth between them; technical share linear
EMP = [(D(2024, 1, 1), 340), (D(2024, 12, 31), 940), (D(2025, 9, 30), 1960), (D(2026, 9, 30), 5300)]
SHARE = [(D(2024, 1, 1), 0.67), (D(2025, 9, 30), 0.61), (D(2026, 9, 30), 0.56)]


def interp(anchors, log):
    xs = np.array([a.toordinal() for a, _ in anchors], float)
    ys = np.array([v for _, v in anchors], float)
    o = np.array([d.toordinal() for d in DAYS], float)
    out = np.interp(o, xs, np.log(ys) if log else ys)
    out[o < xs[0]] = np.nan
    return np.exp(out) if log else out


TOTAL_EMP = interp(EMP, True)
TECH_SHARE = interp(SHARE, False)
TECH = TOTAL_EMP * TECH_SHARE

# Composite (tier 2): computing proxy = R&D - 0.6 x company equity compensation - technical payroll.
# Company cash pay and equity compensation by period from METR/tom-dashboard personnel.json (annualized $B),
# with equity compensation pinned to the appendix's printed 60% amounts where they exist (choices.tsv).
pers = json.load(open('inputs/tomdash-personnel.json'))
cash = dict(zip(pers['categories'], pers['series'][0]['values']))
sbc_dash = dict(zip(pers['categories'], pers['series'][1]['values']))
CASH_PERIODS = [(D(2024, 1, 1), D(2024, 12, 31), cash['2024'] * 1000 * 366 / YEAR),
                (D(2025, 1, 1), D(2025, 6, 30), cash['H1 25'] * 1000 * 181 / YEAR),
                (D(2025, 7, 1), D(2025, 12, 31), cash['H2 25'] * 1000 * 184 / YEAR),
                (D(2026, 1, 1), D(2026, 6, 30), cash['H1 26'] * 1000 * 181 / YEAR),
                (D(2026, 7, 1), D(2026, 9, 30), cash['Q3 26'] * 1000 * 92 / YEAR)]
sbc_h1_25 = sbc_dash['H1 25'] * 1000 * 181 / YEAR            # about 285
sbc_q3_25 = 355 / 0.6 - sbc_h1_25                            # appendix D: 3,594 - 3,239 = 355 is 60% of Jan-Sep 2025
sbc_q4_25 = 1200 - 355 / 0.6                                 # 2025 total 1.2 bn (dashboard note, from the filing)
sbc_h1_26 = 2200                                             # dashboard note: 2.2 bn for H1 2026
sbc_q3_26 = 1953 / 0.6 - sbc_h1_26                           # appendix D: 19,240 - 17,287 = 1,953 is 60% of Jan-Sep 2026
SBC_PERIODS = [(D(2024, 1, 1), D(2024, 12, 31), sbc_dash['2024'] * 1000 * 366 / YEAR),
               (D(2025, 1, 1), D(2025, 6, 30), sbc_h1_25), (D(2025, 7, 1), D(2025, 9, 30), sbc_q3_25),
               (D(2025, 10, 1), D(2025, 12, 31), sbc_q4_25), (D(2026, 1, 1), D(2026, 6, 30), sbc_h1_26),
               (D(2026, 7, 1), D(2026, 9, 30), sbc_q3_26)]
CASH = period_rate(CASH_PERIODS)
SBC = period_rate(SBC_PERIODS)


def compute_proxy(payroll_scale=1.0):
    return RD - 0.6 * SBC - payroll_scale * CASH * TECH_SHARE


def window_mean(series, a, b):
    return np.nanmean(series[IDX[a]:IDX[b] + 1])


if __name__ == '__main__':
    w1 = (T0, TB)
    w2 = (D(2025, 10, 8), D(2026, 9, 25))
    m1, m2 = window_mean(RD, *w1), window_mean(RD, *w2)
    print('S1 annualized R&D: %.3f and %.3f bn, ratio %.3f (printed 3.554, 21.997, 6.19)' % (m1 / 1e3, m2 / 1e3, m2 / m1))
    cum = lambda b: np.nansum(RD[IDX[D(2024, 1, 1)]:IDX[b] + 1]) / YEAR / 1e3
    print('S1 cumulative from Jan 2024: %.2f to 7 Oct 2025, %.2f to 25 Sep 2026 (printed 6.05, 27.23)' % (cum(TB), cum(D(2026, 9, 25))))
    j1 = sum(a for s, e, a in RD_PERIODS if s.year == 2025 and e <= D(2025, 9, 30))
    j2 = sum(a for s, e, a in RD_PERIODS if s.year == 2026)
    print('Jan-Sep R&D: %d and %d (printed 3,594 and 19,240)' % (j1, j2))
    t1, t2 = window_mean(TECH, *w1), window_mean(TECH, *w2)
    print('S2 technical employment: %.0f and %.0f, ratio %.2f (printed about 630, 1,960, 3.10)' % (t1, t2, t2 / t1))
    C = compute_proxy()
    print('compute proxy share of R&D by window: %.2f and %.2f; min proxy %.0f' % (window_mean(C, *w1) / m1, window_mean(C, *w2) / m2, np.nanmin(C[IDX[T0]:])))
    print('60%% SBC Jan-Sep 2025 %.0f, 2026 %.0f (printed 355, 1,953)' % (0.6 * (sbc_h1_25 + sbc_q3_25), 0.6 * (sbc_h1_26 + sbc_q3_26)))
    # growth a year of inputs in each window (log slope of daily series)
    for nm, s in (('R&D', RD), ('compute proxy', C), ('technical staff', TECH)):
        g = []
        for a, b in (w1, w2):
            i, j = IDX[a], IDX[b]
            t = np.arange(j - i + 1) / YEAR
            g.append(np.exp(np.polyfit(t, np.log(s[i:j + 1]), 1)[0]))
        print('growth a year, %s: %.2f before, %.2f after' % (nm, *g))
