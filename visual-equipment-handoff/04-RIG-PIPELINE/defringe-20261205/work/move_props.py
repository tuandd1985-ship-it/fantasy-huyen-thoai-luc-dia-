import numpy as np, json, os, math
from PIL import Image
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
grid_terrain = np.load(f'{BASE}/out3/grid_layout.npy')
L = json.load(open(f'{BASE}/out3/layout.json'))
placements, cross, snapped = L['placements'], L['cross'], L['snapped']
audit = json.load(open('audit_result.json'))
props_audit = {r['i']: r for r in audit['props']}
KEEP_LANDMARK = {0, 1}  # boss cave + elite cave: destination landmarks, entrances verified open
flagged = [r['i'] for r in audit['props'] if r['routes_hit'] and r['kind'] != 'grass' and r['i'] not in KEEP_LANDMARK]
print('to move:', flagged)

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
    cells = []; cur = t
    while cur: cells.append((cur[1], cur[0])); cur = prev[cur]
    return cells
PTS = {k: tuple(v) for k, v in snapped.items()}
pairs = [('safe', 'portal'), ('portal', 'boss'), ('boss', 'ne'), ('ne', 'se'), ('se', 'west'),
         ('west', 'elite'), ('elite', 'safe'), ('safe', 'south'), ('portal', 'se'), ('safe', 'se'), ('west', 'portal')]
# snapped in layout are already on grid_terrain's main region except 'ne'/'west' raw anchors:
def snap_on(grid, x, y):
    lab, n = ndimage.label(~grid)
    sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, n + 1))
    big = int(np.argmax(sizes)) + 1
    gx, gy = int(x / CW), int(y / CH)
    if 0 <= gx < GW and 0 <= gy < GH and lab[gy, gx] == big: return (x, y)
    ys, xs = np.where(lab == big)
    d = np.sqrt((xs - gx) ** 2 + (ys - gy) ** 2); i = int(np.argmin(d))
    return ((xs[i] + 0.5) * CW, (ys[i] + 0.5) * CH)
PTS = {k: snap_on(grid_terrain, v[0], v[1]) for k, v in snapped.items()}
PTS['south'] = snap_on(grid_terrain, 1402, 2177)
lane = set()
for a, b in pairs: lane |= set(bfs_cells(grid_terrain, PTS[a], PTS[b]))
print('lane cells:', len(lane))

_alpha_cache = {}
def sprite_alpha(sprite, w, h):
    key = (sprite, int(w), int(h))
    if key not in _alpha_cache:
        sp = Image.open(f"{BASE}/sheetprops2/{sprite}.png").resize((int(w), int(h)), Image.LANCZOS)
        _alpha_cache[key] = np.asarray(sp)[..., 3]
    return _alpha_cache[key]
def footprint_cells(p, cx, by):
    if p['kind'] == 'grass': return set()
    a = sprite_alpha(p['sprite'], p['w'], p['h'])
    x0, y0 = int(cx - p['w'] / 2), int(by - p['h'])
    h, w = a.shape
    band_h = int(min(h, max(10, 0.20 * h)))
    band = a[h - band_h:, :] > 40
    ys, xs = np.where(band)
    cells = set()
    for yy, xx in zip(ys, xs):
        cells.add((int((y0 + h - band_h + yy) / CH), int((x0 + xx) / CW)))
    maxr = max(r for r, _ in cells) if cells else -1
    return {(r, c) for (r, c) in cells if r >= maxr - 1}

# trail mask (same as audit2)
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
def trail_frac(cx, by):
    x0, x1 = max(0, int(cx - 34)), min(W, int(cx + 34)); y0, y1 = max(0, int(by - 42)), min(H, int(by + 2))
    return float(trail[y0:y1, x0:x1].mean()) if x1 > x0 and y1 > y0 else 0.0

occ = {}
for i, p in enumerate(placements):
    for c in footprint_cells(p, p['cx'], p['by']): occ[c] = i
cur = [dict(p) for p in placements]
def valid(i, p, cx, by, trail_cap):
    w, h = p['w'], p['h']
    if cx - w / 2 < 8 or by - h < 8 or cx + w / 2 > W - 8 or by > H - 8: return None
    # base ground: snow disc
    x0, x1 = max(0, int(cx - 6)), min(W, int(cx + 6)); y0, y1 = max(0, int(by - 10)), min(H, int(by + 2))
    if blocked_px[y0:y1, x0:x1].mean() > 0.10: return None
    cells = footprint_cells(p, cx, by)
    if not cells: return None
    for (r, c) in cells:
        if not (0 <= r < GH and 0 <= c < GW): return None
        if grid_terrain[r, c]: return None
        if (r, c) in lane: return None
        if occ.get((r, c), i) != i: return None
    for (kx, ky) in snapped.values():
        if math.hypot(cx - kx, by - ky) < 105: return None
    for c in cross.values():
        if abs(cx - c['cx']) < c['w'] / 2 + 46 and abs(by - c['y']) < 120: return None
    for j, q in enumerate(cur):
        if j == i: continue
        if abs(cx - q['cx']) < (w + q['w']) / 2 + 12 and abs(by - q['by']) < (h + q['h']) / 2 + 8: return None
    tf = trail_frac(cx, by)
    if tf > trail_cap: return None
    return cells, tf

moves = []
for i in flagged:
    p = cur[i]
    old_cells = footprint_cells(p, p['cx'], p['by'])
    for c in old_cells: occ.pop(c, None)
    found = None
    for trail_cap in (0.20, 0.35, 1.0):
        for r in range(20, 361, 20):
            cands = []
            for k in range(24):
                ang = 2 * math.pi * k / 24
                cx = p['cx'] + r * math.cos(ang); by = p['by'] + r * math.sin(ang)
                v = valid(i, p, cx, by, trail_cap)
                if v: cands.append((v[1], k, cx, by, v[0]))
            if cands:
                cands.sort()
                _, _, cx, by, cells = cands[0]
                found = (cx, by, cells, trail_cap)
                break
        if found: break
    if not found:
        print(f'  !! prop {i} {p["sprite"]} NO SPOT FOUND - keeping original')
        for c in old_cells: occ[c] = i
        continue
    cx, by, cells, cap = found
    for c in cells: occ[c] = i
    moves.append({'i': i, 'sprite': p['sprite'], 'kind': p['kind'],
                  'from': [round(p['cx']), round(p['by'])], 'to': [round(cx), round(by)],
                  'dist': round(math.hypot(cx - p['cx'], by - p['by'])), 'trail_cap_used': cap})
    cur[i]['cx'], cur[i]['by'] = float(cx), float(by)
    print(f"  moved {i} {p['sprite']} ({moves[-1]['from']}) -> ({moves[-1]['to']}) d={moves[-1]['dist']} cap={cap}")
json.dump({'placements': cur, 'cross': cross, 'snapped': snapped}, open('layout34.json', 'w'), indent=1)
json.dump(moves, open('moves.json', 'w'), indent=1)
print('moves total:', len(moves))
