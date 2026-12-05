import numpy as np, json, os, math
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

rng = np.random.default_rng(33)
os.makedirs('out3/parts', exist_ok=True)
bg = Image.open('bg4_world.png').convert('RGB')
arr = np.asarray(bg).astype(np.float32) / 255.0
H, W = 2244, 2804
R, G, B = arr[..., 0], arr[..., 1], arr[..., 2]
mx = arr.max(axis=2); mn = arr.min(axis=2)
S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
V = mx
water = (S > 0.55) & (V > 0.75)
water = ndimage.binary_fill_holes(water)
water = ndimage.binary_closing(water, iterations=1)
rock = np.load('rock2.npy')
blocked_px = water | rock
print('water %:', round(water.mean()*100, 1), 'rock %:', round(rock.mean()*100, 1))

GW, GH = 100, 80
CW, CH = W/GW, H/GH
cell_id = (np.arange(H)[:, None] // CH).astype(int) * GW + (np.arange(W)[None, :] // CW).astype(int)
frac = ndimage.mean(blocked_px.astype(np.float32), cell_id, np.arange(GH*GW)).reshape(GH, GW)
base = frac >= 0.35
print('base blocked cells:', int(base.sum()), f"({base.mean()*100:.1f}%)")

def regions(bmp):
    lab, n = ndimage.label(~bmp)
    sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, n+1))
    return lab, n, sizes
lab, n, sizes = regions(base)
big = int(np.argmax(sizes)) + 1
print('regions:', n, 'sizes:', sorted(sizes.astype(int), reverse=True)[:5])
PTS = {'safe': (0.485, 0.881), 'elite': (0.035, 0.044), 'boss': (0.945, 0.056), 'portal': (0.565, 0.344),
       'west': (0.03, 0.5), 'ne': (0.97, 0.22), 'se': (0.97, 0.78), 'south': (0.5, 0.97)}
def snap_info(bmp, lab, big, fx, fy):
    gx, gy = int(fx*GW), int(fy*GH)
    if 0 <= gx < GW and 0 <= gy < GH and lab[gy, gx] == big: return (gx, gy, 0)
    ys, xs = np.where(lab == big)
    d = np.sqrt((xs-gx)**2 + (ys-gy)**2)
    i = int(np.argmin(d))
    return (int(xs[i]), int(ys[i]), float(d[i]))
for k, (fx, fy) in PTS.items():
    gx, gy, d = snap_info(base, lab, big, fx, fy)
    print(f'{k}: cell ({gx},{gy}) snap {d:.1f} cells -> world ({int((gx+0.5)*CW)}, {int((gy+0.5)*CH)})')

# ---------- bridges ----------
wlab, wn = ndimage.label(water)
wsizes = ndimage.sum_labels(np.ones_like(wlab, dtype=np.float32), wlab, np.arange(1, wn+1))
river_lab = int(np.argmax(wsizes)) + 1
print('river component px:', int(wsizes[river_lab-1]))
def find_crossing(target_y, xwin=None):
    best = None
    for y in range(max(0, target_y-190), min(H, target_y+190)):
        row = wlab[y] == river_lab
        if not row.any(): continue
        xs = np.where(row)[0]
        # main run containing the median
        runs = []
        start = xs[0]; prev = xs[0]
        for x in xs[1:]:
            if x - prev > 30: runs.append((start, prev)); start = x
            prev = x
        runs.append((start, prev))
        if xwin: runs = [r for r in runs if xwin[0] <= (r[0]+r[1])/2 <= xwin[1]]
        if not runs: continue
        x0, x1 = max(runs, key=lambda r: r[1]-r[0])
        span = x1 - x0
        if span < 90 or span > 340: continue
        score = abs(y - target_y) + span * 0.35
        if best is None or score < best[0]: best = (score, y, x0, x1)
    return best
cross = {}
for name, ty, xw in (('upper', 560, None), ('mid', 1000, None), ('lower', 1380, (1750, 2350))):
    b = find_crossing(ty, xw)
    cross[name] = {'y': b[1], 'x0': int(b[2]), 'x1': int(b[3]), 'cx': int((b[2]+b[3])/2), 'span': int(b[3]-b[2])}
    print('crossing', name, cross[name])
BR_SPRITES = {'upper': 's1_q48', 'mid': 's1_q47', 'lower': 's1_q49'}
grid = base.copy()
for name, c in cross.items():
    c['w'] = max(250, c['span'] + 160)
    c['sprite'] = BR_SPRITES[name]
    hw = 42  # corridor half width (84px)
    hl = c['span']/2 + 75
    gx0 = max(0, int((c['cx']-hl)/CW)); gx1 = min(GW-1, int((c['cx']+hl)/CW))
    gy0 = max(0, int((c['y']-hw)/CH)); gy1 = min(GH-1, int((c['y']+hw)/CH))
    for gy in range(gy0, gy1+1):
        for gx in range(gx0, gx1+1):
            px, py = (gx+0.5)*CW, (gy+0.5)*CH
            if abs(px - c['cx']) <= hl and abs(py - c['y']) <= hw:
                grid[gy, gx] = False
lab, n, sizes = regions(grid)
big = int(np.argmax(sizes)) + 1
print('after bridges: regions:', n, 'largest:', int(sizes[big-1]))
for k, (fx, fy) in PTS.items():
    gx, gy, d = snap_info(grid, lab, big, fx, fy)
    print(f'  {k}: snap {d:.1f} cells')
json.dump({'cross': cross, 'base_blocked': int(base.sum())}, open('out3/bridges.json', 'w'), indent=1)
np.save('out3/base_grid.npy', base)
np.save('out3/grid_after_bridges.npy', grid)
