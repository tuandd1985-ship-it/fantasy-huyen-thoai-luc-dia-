import numpy as np, json, os, math
from PIL import Image
from scipy import ndimage
from collections import deque
BASE = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2')
W, H = 2804, 2244; GW, GH = 100, 80; CW, CH = W / GW, H / GH
arr = np.asarray(Image.open(f'{BASE}/bg4_world.png').convert('RGB')).astype(np.float32) / 255.0
mx = arr.max(axis=2); mn = arr.min(axis=2)
S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
water = (S > 0.55) & (mx > 0.75); water = ndimage.binary_fill_holes(water); water = ndimage.binary_closing(water, iterations=1)
blocked_px = water | np.load(f'{BASE}/rock2.npy')
grid_terrain = np.load(f'{BASE}/out3/grid_layout.npy')
L = json.load(open('layout34.json'))
placements, cross, snapped = L['placements'], L['cross'], L['snapped']
L0 = json.load(open(f'{BASE}/out3/layout.json'))
def snap_on(grid, x, y):
    lab, n = ndimage.label(~grid)
    sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, n + 1))
    big = int(np.argmax(sizes)) + 1
    gx, gy = int(x / CW), int(y / CH)
    if 0 <= gx < GW and 0 <= gy < GH and lab[gy, gx] == big: return (x, y)
    ys, xs = np.where(lab == big); d = np.sqrt((xs - gx) ** 2 + (ys - gy) ** 2); i = int(np.argmin(d))
    return ((xs[i] + 0.5) * CW, (ys[i] + 0.5) * CH)
def bfs(grid, p0, p1):
    s = (int(p0[0] / CW), int(p0[1] / CH)); t = (int(p1[0] / CW), int(p1[1] / CH))
    prev = {s: None}; q = deque([s])
    while q:
        cx, cy = q.popleft()
        if (cx, cy) == t: break
        for dx, dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            nx, ny = cx+dx, cy+dy
            if not (0 <= nx < GW and 0 <= ny < GH) or grid[ny, nx]: continue
            if dx and dy and (grid[cy, nx] or grid[ny, cx]): continue
            if (nx, ny) not in prev: prev[(nx, ny)] = (cx, cy); q.append((nx, ny))
    out = set(); cur = t
    while cur: out.add((cur[1], cur[0])); cur = prev[cur]
    return out
PTS = {k: snap_on(grid_terrain, v[0], v[1]) for k, v in snapped.items()}
PTS['south'] = snap_on(grid_terrain, 1402, 2177)
lane = set()
for a, b in [('safe','portal'),('portal','boss'),('boss','ne'),('ne','se'),('se','west'),('west','elite'),('elite','safe'),('safe','south'),('portal','se'),('safe','se'),('west','portal')]:
    lane |= bfs(grid_terrain, PTS[a], PTS[b])
_cache = {}
def fp(sprite, w, h, cx, by):
    key = (sprite, int(w), int(h))
    if key not in _cache:
        sp = Image.open(f"{BASE}/sheetprops2/{sprite}.png").resize((int(w), int(h)), Image.LANCZOS)
        _cache[key] = np.asarray(sp)[..., 3]
    a = _cache[key]
    x0, y0 = int(cx - w / 2), int(by - h)
    hh, ww = a.shape
    band_h = int(min(hh, max(10, 0.20 * hh)))
    band = a[hh - band_h:, :] > 40
    ys, xs = np.where(band)
    cells = set()
    for yy, xx in zip(ys, xs): cells.add((int((y0 + hh - band_h + yy) / CH), int((x0 + xx) / CW)))
    maxr = max(r for r, _ in cells) if cells else -1
    return {(r, c) for (r, c) in cells if r >= maxr - 1}
occ = {}
for i, p in enumerate(placements):
    if i == 2: continue
    for c in fp(p['sprite'], p['w'], p['h'], p['cx'], p['by']): occ[c] = i
p0 = L0['placements'][2]
def valid(cx, by, w, h):
    if cx - w/2 < 8 or by - h < 8 or cx + w/2 > W - 8 or by > H - 8: return False
    x0, x1 = max(0, int(cx-6)), min(W, int(cx+6)); y0, y1 = max(0, int(by-10)), min(H, int(by+2))
    if blocked_px[y0:y1, x0:x1].mean() > 0.10: return False
    cells = fp(p0['sprite'], w, h, cx, by)
    if any(not (0 <= r < GH and 0 <= c < GW) or grid_terrain[r, c] for (r, c) in cells): return False
    if cells & lane: return False
    if any(c in occ for c in cells): return False
    if any(math.hypot(cx - kx, by - ky) < 105 for (kx, ky) in snapped.values()): return False
    if any(abs(cx - c['cx']) < c['w']/2 + 46 and abs(by - c['y']) < 120 for c in cross.values()): return False
    for j, q in enumerate(placements):
        if j == 2: continue
        if abs(cx - q['cx']) < (w + q['w'])/2 + 12 and abs(by - q['by']) < (h + q['h'])/2 + 8: return False
    return True
best = None
for scale in (1.0, 0.9, 0.85, 0.8, 0.75, 0.7):
    w, h = p0['w'] * scale, p0['h'] * scale
    found = []
    for r in range(0, 281, 10):
        for k in range(36):
            ang = 2 * math.pi * k / 36
            cx, by = p0['cx'] + r * math.cos(ang), p0['by'] + r * math.sin(ang)
            if valid(cx, by, w, h): found.append((r, round(cx), round(by)))
        if found: break
    print(f'scale {scale} (w={w:.0f}):', found[:3] if found else 'none within 280px')
    if found:
        best = (scale, w, h, found[0][1], found[0][2], found[0][0])
        break
if best:
    scale, w, h, cx, by, dist = best
    p = placements[2]
    p['cx'], p['by'], p['w'], p['h'] = float(cx), float(by), float(w), float(h)
    json.dump({'placements': placements, 'cross': cross, 'snapped': snapped}, open('layout34.json', 'w'), indent=1)
    moves = json.load(open('moves.json'))
    moves.append({'i': 2, 'sprite': p['sprite'], 'kind': p['kind'], 'from': [1150, 1560],
                  'to': [cx, by], 'dist': dist, 'scale': scale, 'note': 'scaled down to fit off-lane by the lake cliff'})
    moves.sort(key=lambda m: m['i'])
    json.dump(moves, open('moves.json', 'w'), indent=1)
    print('prop2 fixed:', best)
