import numpy as np, json, os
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

def main_region(grid):
    lab, n = ndimage.label(~grid)
    sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, n + 1))
    return lab, int(np.argmax(sizes)) + 1
def snap_on(grid, x, y):
    lab, big = main_region(grid)
    gx, gy = int(x / CW), int(y / CH)
    if 0 <= gx < GW and 0 <= gy < GH and lab[gy, gx] == big: return (x, y)
    ys, xs = np.where(lab == big)
    d = np.sqrt((xs - gx) ** 2 + (ys - gy) ** 2); i = int(np.argmin(d))
    return ((xs[i] + 0.5) * CW, (ys[i] + 0.5) * CH)
def bfs_cells(grid, p0, p1):
    s = (int(p0[0] / CW), int(p0[1] / CH)); t = (int(p1[0] / CW), int(p1[1] / CH))
    prev = {s: None}; q = deque([s])
    while q:
        cx, cy = q.popleft()
        if (cx, cy) == t: break
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
            nx, ny = cx + dx, cy + dy
            if not (0 <= nx < GW and 0 <= ny < GH) or grid[ny, nx]: continue
            if dx and dy and (grid[cy, nx] or grid[ny, cx]): continue
            if (nx, ny) not in prev: prev[(nx, ny)] = (cx, cy); q.append((nx, ny))
    if t not in prev: return []
    cells = []; cur = t
    while cur: cells.append(cur); cur = prev[cur]
    return cells
PTS = {k: snap_on(grid_terrain, v[0], v[1]) for k, v in snapped.items()}
PTS['south'] = snap_on(grid_terrain, 1402, 2177)
pairs = [('safe', 'portal'), ('portal', 'boss'), ('boss', 'ne'), ('ne', 'se'), ('se', 'west'),
         ('west', 'elite'), ('elite', 'safe'), ('safe', 'south'), ('portal', 'se'), ('safe', 'se'), ('west', 'portal')]
route_cells = {}
corridor = np.zeros((GH, GW), dtype=bool)
for a, b in pairs:
    cells = bfs_cells(grid_terrain, PTS[a], PTS[b])
    assert cells, f'BFS terrain fail {a}->{b}'
    route_cells[f'{a}->{b}'] = {(y, x) for (x, y) in cells}  # store as (row, col)
    for (x, y) in cells: corridor[y, x] = True
corridor_near = ndimage.binary_dilation(corridor, iterations=1)

# trails, relaxed
half = arr[::2, ::2]
hmx = half.max(axis=2); hmn = half.min(axis=2)
hS = np.where(hmx > 0, (hmx - hmn) / np.maximum(hmx, 1e-6), 0)
lum = half.mean(axis=2)
mu = ndimage.uniform_filter(lum, 9); var = ndimage.uniform_filter(lum * lum, 9) - mu * mu
smooth = np.sqrt(np.maximum(var, 0)) < 0.045
trail_h = (hmx > 0.86) & (hS < 0.17) & smooth & ~blocked_px[::2, ::2]
trail_h = ndimage.binary_closing(trail_h, iterations=2)
lab, n = ndimage.label(trail_h)
if n:
    sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, n + 1))
    trail_h = np.isin(lab, [l for l in range(1, n + 1) if sizes[l - 1] >= 1200])
trail = ndimage.zoom(trail_h.astype(np.float32), 2, order=0)[:H, :W] > 0.5
print(f'trail px: {trail.mean()*100:.1f}%')

def footprint_cells(p, cx=None, by=None):
    cx = p['cx'] if cx is None else cx; by = p['by'] if by is None else by
    sp = Image.open(f"{BASE}/sheetprops2/{p['sprite']}.png").resize((int(p['w']), int(p['h'])), Image.LANCZOS)
    a = np.asarray(sp)[..., 3]
    x0, y0 = int(cx - p['w'] / 2), int(by - p['h'])
    h, w = a.shape
    if p['kind'] == 'grass': return set()
    band_h = int(min(h, max(10, 0.20 * h)))
    band = a[h - band_h:, :] > 40
    ys, xs = np.where(band)
    cells = set()
    for yy, xx in zip(ys, xs):
        cells.add((int((y0 + h - band_h + yy) / CH), int((x0 + xx) / CW)))
    maxr = max(r for r, _ in cells) if cells else -1
    return {(r, c) for (r, c) in cells if r >= maxr - 1}

report = []
for i, p in enumerate(placements):
    cells = footprint_cells(p)
    hits = [rn for rn, rc in route_cells.items() if cells & rc]
    near = any(corridor_near[r, c] for (r, c) in cells if 0 <= r < GH and 0 <= c < GW)
    # trail: fraction of footprint-adjacent ground disc on trail
    cx, by = p['cx'], p['by']
    x0, x1 = max(0, int(cx - 34)), min(W, int(cx + 34)); y0, y1 = max(0, int(by - 42)), min(H, int(by + 2))
    tf = float(trail[y0:y1, x0:x1].mean()) if x1 > x0 and y1 > y0 else 0.0
    report.append({'i': i, 'sprite': p['sprite'], 'kind': p['kind'], 'cx': round(cx), 'by': round(by),
                   'w': round(p['w']), 'h': round(p['h']), 'cells': sorted(cells),
                   'routes_hit': hits, 'near_route': bool(near), 'trail_frac': round(tf, 2)})
on = [r for r in report if r['routes_hit'] and r['kind'] != 'grass']
print(f'ON natural lane: {len(on)}')
for r in on: print('  ON ', r['i'], r['sprite'], r['kind'], (r['cx'], r['by']), r['routes_hit'], 'trail', r['trail_frac'])
json.dump({'props': report, 'pts': {k: [round(v[0]), round(v[1])] for k, v in PTS.items()},
           'corridor': corridor.astype(int).tolist()}, open('audit_result.json', 'w'), indent=1)
ov = bg.convert('RGBA')
oa = np.zeros((H, W, 4), dtype=np.uint8)
cm = np.asarray(Image.fromarray((corridor * 255).astype(np.uint8)).resize((W, H), Image.NEAREST)) > 127
oa[cm] = [255, 60, 60, 120]
oa[trail & ~blocked_px] = [255, 220, 0, 60]
ov.alpha_composite(Image.fromarray(oa))
d = ImageDraw.Draw(ov)
for r in report:
    col = (255, 0, 255) if r in on else (0, 120, 255)
    d.rectangle([r['cx'] - r['w'] / 2, r['by'] - r['h'], r['cx'] + r['w'] / 2, r['by']], outline=col, width=3)
ov.convert('RGB').resize((1402, 1122)).save('audit_overlay.png')
print('overlay saved')
