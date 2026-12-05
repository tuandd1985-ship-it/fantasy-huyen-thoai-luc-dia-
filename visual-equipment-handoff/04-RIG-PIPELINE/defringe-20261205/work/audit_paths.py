import numpy as np, json, os, math
from PIL import Image, ImageDraw
from scipy import ndimage
from collections import deque
BASE = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2')
W, H = 2804, 2244; GW, GH = 100, 80; CW, CH = W / GW, H / GH
bg = Image.open(f'{BASE}/bg4_world.png').convert('RGB')
arr = np.asarray(bg).astype(np.float32) / 255.0
mx = arr.max(axis=2); mn = arr.min(axis=2)
S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
water = (S > 0.55) & (mx > 0.75)
water = ndimage.binary_fill_holes(water); water = ndimage.binary_closing(water, iterations=1)
rock = np.load(f'{BASE}/rock2.npy')
blocked_px = water | rock
grid_final = np.array(json.load(open(f'{BASE}/out3/newgrid.json'))['grid'], dtype=bool)
grid_terrain = np.load(f'{BASE}/out3/grid_layout.npy')
L = json.load(open(f'{BASE}/out3/layout.json'))
placements, cross, snapped = L['placements'], L['cross'], L['snapped']

# ---------- functional corridor: BFS routes on final grid ----------
def bfs_cells(p0, p1):
    s = (int(p0[0] / CW), int(p0[1] / CH)); t = (int(p1[0] / CW), int(p1[1] / CH))
    prev = {s: None}; q = deque([s])
    while q:
        cx, cy = q.popleft()
        if (cx, cy) == t: break
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
            nx, ny = cx + dx, cy + dy
            if not (0 <= nx < GW and 0 <= ny < GH) or grid_final[ny, nx]: continue
            if dx and dy and (grid_final[cy, nx] or grid_final[ny, cx]): continue
            if (nx, ny) not in prev: prev[(nx, ny)] = (cx, cy); q.append((nx, ny))
    if t not in prev: return []
    cells = []; cur = t
    while cur: cells.append(cur); cur = prev[cur]
    return cells
# snap functional points onto the final grid's main walkable region (as the game does)
_lab, _n = ndimage.label(~grid_final)
_sizes = ndimage.sum_labels(np.ones_like(_lab, dtype=np.float32), _lab, np.arange(1, _n + 1))
_big = int(np.argmax(_sizes)) + 1
_ys, _xs = np.where(_lab == _big)
def snap_pt(x, y):
    gx, gy = int(x / CW), int(y / CH)
    if 0 <= gx < GW and 0 <= gy < GH and _lab[gy, gx] == _big: return (x, y)
    d = np.sqrt((_xs - gx) ** 2 + (_ys - gy) ** 2); i = int(np.argmin(d))
    return ((_xs[i] + 0.5) * CW, (_ys[i] + 0.5) * CH)
PTS = {k: snap_pt(v[0], v[1]) for k, v in snapped.items()}
PTS['south'] = snap_pt(1402, 2177)
print('snapped PTS:', {k: (round(v[0]), round(v[1])) for k, v in PTS.items()})
pairs = [('safe', 'portal'), ('portal', 'boss'), ('boss', 'ne'), ('ne', 'se'), ('se', 'west'),
         ('west', 'elite'), ('elite', 'safe'), ('safe', 'south'), ('portal', 'se'), ('safe', 'se'), ('west', 'portal')]
corridor = np.zeros((GH, GW), dtype=bool)
for a, b in pairs:
    cells = bfs_cells(PTS[a], PTS[b])
    assert cells, f'BFS fail {a}->{b}'
    for (x, y) in cells: corridor[y, x] = True
corridor_d = ndimage.binary_dilation(corridor, iterations=1)

# ---------- painted trail mask (half res) ----------
half = arr[::2, ::2]
hmx = half.max(axis=2); hmn = half.min(axis=2)
hS = np.where(hmx > 0, (hmx - hmn) / np.maximum(hmx, 1e-6), 0)
lum = half.mean(axis=2)
mu = ndimage.uniform_filter(lum, 9); var = ndimage.uniform_filter(lum * lum, 9) - mu * mu
smooth = np.sqrt(np.maximum(var, 0)) < 0.028
trail_h = (hmx > 0.90) & (hS < 0.13) & smooth & ~blocked_px[::2, ::2]
trail_h = ndimage.binary_closing(trail_h, iterations=2)
trail_h = ndimage.binary_opening(trail_h, iterations=1)
lab, n = ndimage.label(trail_h)
if n:
    sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, n + 1))
    trail_h = np.isin(lab, [l for l in range(1, n + 1) if sizes[l - 1] >= 2500])
trail = ndimage.zoom(trail_h.astype(np.float32), 2, order=0)[:H, :W] > 0.5
# trail cells: >40% trail px
cell_id = (np.arange(H)[:, None] // CH).astype(int) * GW + (np.arange(W)[None, :] // CW).astype(int)
tfrac = ndimage.mean(trail.astype(np.float32), cell_id, np.arange(GH * GW)).reshape(GH, GW)
trail_cells = tfrac > 0.40
print(f'trail px: {trail.mean()*100:.1f}% of map; trail cells: {int(trail_cells.sum())}')

# ---------- per-prop footprint (round-33 rule, ORIGINAL alpha) ----------
def footprint_cells(p):
    sp = Image.open(f"{BASE}/sheetprops2/{p['sprite']}.png").resize((int(p['w']), int(p['h'])), Image.LANCZOS)
    a = np.asarray(sp)[..., 3]
    x0, y0 = int(p['cx'] - p['w'] / 2), int(p['by'] - p['h'])
    h, w = a.shape
    if p['kind'] == 'grass': return set(), (x0, y0)
    band_h = int(min(h, max(10, 0.20 * h)))
    band = a[h - band_h:, :] > 40
    ys, xs = np.where(band)
    cells = set()
    for yy, xx in zip(ys, xs):
        cells.add((int((y0 + h - band_h + yy) / CH), int((x0 + xx) / CW)))
    maxr = max(r for r, _ in cells) if cells else -1
    return {(r, c) for (r, c) in cells if r >= maxr - 1}, (x0, y0)

def trail_disc_frac(cx, by, r=30):
    x0, x1 = max(0, int(cx - r)), min(W, int(cx + r))
    y0, y1 = max(0, int(by - 8 - r)), min(H, int(by - 8 + r))
    if x1 <= x0 or y1 <= y0: return 0.0
    yy, xx = np.mgrid[y0:y1, x0:x1]
    disc = (xx - cx) ** 2 + (yy - (by - 8)) ** 2 <= r * r
    return float(trail[y0:y1, x0:x1][disc].mean()) if disc.any() else 0.0

report = []
for i, p in enumerate(placements):
    cells, _ = footprint_cells(p)
    f_corr = any(corridor_d[r, c] for (r, c) in cells if 0 <= r < GH and 0 <= c < GW)
    f_trail_cell = any(trail_cells[r, c] for (r, c) in cells if 0 <= r < GH and 0 <= c < GW)
    tf = trail_disc_frac(p['cx'], p['by'])
    f_trail = f_trail_cell or tf > 0.30
    report.append({'i': i, 'sprite': p['sprite'], 'kind': p['kind'], 'cx': round(p['cx']), 'by': round(p['by']),
                   'w': round(p['w']), 'h': round(p['h']), 'cells': len(cells),
                   'on_corridor': bool(f_corr), 'on_trail': bool(f_trail), 'trail_disc': round(tf, 2)})
flagged = [r for r in report if (r['on_corridor'] or r['on_trail']) and r['kind'] != 'grass']
print(f'placements {len(report)}; flagged (excl grass): {len(flagged)}')
for r in flagged: print('  FLAG', r)
json.dump({'props': report, 'flagged': [r['i'] for r in flagged]}, open('audit_result.json', 'w'), indent=1)
# overlay visual: bg + corridor (red) + trail (yellow alpha) + flagged props (magenta boxes)
ov = bg.convert('RGBA')
ovl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
oa = np.asarray(ovl)
cm = ndimage.zoom(corridor_d.astype(np.float32), (CH, CW), order=0)[:H, :W] > 0.5
oa[cm] = [255, 60, 60, 110]
oa[trail & ~blocked_px] = [255, 220, 0, 70]
ovl = Image.fromarray(oa)
ov.alpha_composite(ovl)
d = ImageDraw.Draw(ov)
for r in report:
    col = (255, 0, 255) if r in flagged else (0, 120, 255)
    d.rectangle([r['cx'] - r['w'] / 2, r['by'] - r['h'], r['cx'] + r['w'] / 2, r['by']], outline=col, width=3)
ov.convert('RGB').resize((1402, 1122)).save('audit_overlay.png')
print('overlay saved')
