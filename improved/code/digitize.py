"""Read the AECI scores of Anthropic model snapshots off METR's public chart (aeci-main.png).

Calibrates the axes on the tick strokes, finds filled and hollow circle markers with a disk match,
names them by their x position against the chart's labels, and writes inputs/aeci_points.csv.
Run from the working folder: python3 code/digitize.py
"""
import datetime as dt
import numpy as np
from PIL import Image
from scipy import ndimage

IMG = 'inputs/aeci-main.png'
im = np.array(Image.open(IMG).convert('RGB')).astype(int)
H, W, _ = im.shape

# ---- axis calibration on tick strokes
gray = (abs(im[:, :, 0] - im[:, :, 1]) < 12) & (abs(im[:, :, 1] - im[:, :, 2]) < 12) & (im[:, :, 0] < 160)
# y ticks: short strokes left of the axis (x 110 to 114); labels 120..190 every 10
ycol = gray[:, 111]
yt = [y for y in np.where(ycol)[0] if 300 < y < 1300]
# group consecutive rows
groups = np.split(np.array(yt), np.where(np.diff(yt) > 2)[0] + 1)
ypix = [g.mean() for g in groups]
# the known strokes found were 381 509 636 764 1019 1274 (150 and 130 strokes are lighter); map by spacing
vals = [190 - round((p - ypix[0]) / ((ypix[-1] - ypix[0]) / 7)) * 10 for p in ypix]
ky, cy = np.polyfit(ypix, vals, 1)
# x ticks: strokes below the axis, row 1323; first day of Apr, Jul, Oct, Jan from Apr 2024 to Oct 2026
xs = np.where(gray[1321, :])[0]
xg = np.split(xs, np.where(np.diff(xs) > 2)[0] + 1)
xpix = [g.mean() for g in xg]
months = []
d = dt.date(2024, 4, 1)
while d <= dt.date(2026, 10, 1):
    months.append(d)
    d = dt.date(d.year + (d.month + 3 > 12), (d.month + 3 - 1) % 12 + 1, 1)
# tick pixels may miss some months (lighter strokes); assign each found stroke to the nearest month on a rough scale
rough = np.polyfit([xpix[0], xpix[-1]], [months[0].toordinal(), months[-1].toordinal()], 1)
pairs = []
for p in xpix:
    o = np.polyval(rough, p)
    m = min(months, key=lambda m: abs(m.toordinal() - o))
    pairs.append((p, m.toordinal()))
kx, cx = np.polyfit([p for p, _ in pairs], [o for _, o in pairs], 1)


def to_date(x):
    return dt.date.fromordinal(int(round(kx * x + cx)))


def to_score(y):
    return ky * y + cy

# ---- markers
green = (abs(im[:, :, 0] - 26) < 20) & (abs(im[:, :, 1] - 112) < 20) & (abs(im[:, :, 2] - 72) < 20)
orange = (abs(im[:, :, 0] - 217) < 20) & (abs(im[:, :, 1] - 119) < 20) & (abs(im[:, :, 2] - 79) < 20)
plot = np.zeros_like(green)
plot[150:1315, 120:1700] = True   # plot area only (legend excluded)


def disk(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (xx ** 2 + yy ** 2 <= r * r).astype(float)


def ring(r_in, r_out):
    yy, xx = np.mgrid[-r_out:r_out + 1, -r_out:r_out + 1]
    rr = xx ** 2 + yy ** 2
    return ((rr <= r_out ** 2) & (rr >= r_in ** 2)).astype(float)

# marker radius from an isolated filled marker (3.5 Sonnet near x 335)
lab, n = ndimage.label(green & plot)
sizes = ndimage.sum(green & plot, lab, range(1, n + 1))
R = 8
pts = []
for colour, mask in (('public', green), ('internal', orange)):
    m = (mask & plot).astype(float)
    k = disk(R)
    score = ndimage.convolve(m, k, mode='constant') / k.sum()
    # filled markers: the disk is almost full of the colour
    peaks = (score == ndimage.maximum_filter(score, size=2 * R - 3)) & (score > 0.80)
    for y, x in zip(*np.where(peaks)):
        pts.append(dict(colour=colour, fill='filled', px=x, py=y, s=score[y, x]))
    # hollow markers: a ring of colour with a white inside
    kr = ring(R - 1, R + 1)
    rs = ndimage.convolve(m, kr, mode='constant') / kr.sum()
    white = (im.min(axis=2) > 240).astype(float)
    kin = disk(R - 3)
    ws = ndimage.convolve(white, kin, mode='constant') / kin.sum()
    hp = (rs == ndimage.maximum_filter(rs, size=2 * R - 3)) & (rs > 0.45) & (ws > 0.90) & plot
    for y, x in zip(*np.where(hp)):
        pts.append(dict(colour=colour, fill='hollow', px=x, py=y, s=rs[y, x]))

# merge duplicate peaks within 3 px
out = []
for p in sorted(pts, key=lambda p: -p['s']):
    if all((p['px'] - q['px']) ** 2 + (p['py'] - q['py']) ** 2 > 36 or p['fill'] != q['fill'] for q in out):
        out.append(p)
out.sort(key=lambda p: (p['px'], p['py']))

# names: frontier markers in date order as labelled on the chart (16); hollow markers named by their side labels
frontier_names = ['Claude 3 Opus', 'Claude 3.5 Sonnet', 'Claude 3.5 Sonnet New', 'Claude 3.7 Sonnet', 'Claude Opus 4',
                  'Claude Sonnet 4.5', 'Claude Opus 4.5', 'Claude Opus 4.6', 'Mythos Preview Early', 'Mythos Preview',
                  'Mythos 5', 'Model 2 Early', 'Model 2', 'Model 3 Early', 'Model 3', 'Model 4']
hollow_names = {'Opus 4.7': 160, 'Opus 4.8': 163.4, 'Opus 5': 169.3, 'Mythos 5.1': 172.5, 'Opus 5.5': 174.6}
filled = [p for p in out if p['fill'] == 'filled']
hollow = [p for p in out if p['fill'] == 'hollow']
print('filled', len(filled), 'hollow', len(hollow))
rows = []
for i, p in enumerate(filled):
    nm = frontier_names[i] if len(filled) == 16 else f'filled_{i}'
    rows.append((nm, to_date(p['px']), round(to_score(p['py']), 2), 'filled', p['colour'], p['px'], p['py']))
for p in hollow:
    sc = to_score(p['py'])
    nm = min(hollow_names, key=lambda k: abs(hollow_names[k] - sc))
    rows.append((nm, to_date(p['px']), round(sc, 2), 'hollow', p['colour'], p['px'], p['py']))
with open('inputs/aeci_points.csv', 'w') as f:
    f.write('name,date,score,fill,colour,px,py\n')
    for r in rows:
        f.write(','.join(str(v) for v in r) + '\n')
        print(r)
print('y calibration: score = %.5f * py + %.3f; ticks used %s' % (ky, cy, [(round(a), b) for a, b in zip(ypix, vals)]))
print('x calibration: %d ticks; date(px=%.1f..%.1f)' % (len(pairs), xpix[0], xpix[-1]))
