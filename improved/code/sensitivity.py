"""Diagnostics only, never the match: the composite at lambda 0.75 with the technical payroll scaled by 0, 0.5, 1, 1.5.
Run after fit.py: python3 code/sensitivity.py (writes out/diagnostics.csv)."""
import sys, io, contextlib, shutil
sys.argv = ['fit.py']
sys.path.insert(0, 'code')
shutil.copy('out/fit_log.txt', 'out/fit_log.keep')
with contextlib.redirect_stdout(io.StringIO()):
    import fit as F
shutil.move('out/fit_log.keep', 'out/fit_log.txt')
rows = []
for s in (0.0, 0.5, 1.0, 1.5):
    r = F.fit(F.series('comp:%s' % s), 0.75, F.y, F.obs_idx)
    rows.append('composite lambda 0.75, payroll x %.1f,%.4f,%.3f' % (s, r.x[2], 1 - r.x[2] / F.KAPPA))
open('out/diagnostics.csv', 'w').write('variant,beta,phi\n' + '\n'.join(rows) + '\n')
print(open('out/diagnostics.csv').read())
