import numpy as np, json, os, math
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

rng = np.random.default_rng(33)
os.makedirs('out3/parts', exist_ok=True)
bg = Image.open('bg4_world.png').convert('RGB')
arr = np.asarray(bg).astype(np.float32) / 255.0
H, W = 2244, 2804
mx = arr.max(axis=2); mn = arr.min(axis=2)
S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
water = (S > 0.55) & (arr.max(axis=2) > 0.75)
water = ndimage.binary_fill_holes(water); water = ndimage.binary_closing(water, iterations=1)
rock = np.load('rock2.npy')
blocked_px = water | rock
GW, GH = 100, 80; CW, CH = W/GW, H/GH
cell_id = (np.arange(H)[:, None] // CH).astype(int) * GW + (np.arange(W)[None, :] // CW).astype(int)
frac = ndimage.mean(blocked_px.astype(np.float32), cell_id, np.arange(GH*GW)).reshape(GH, GW)
grid = frac >= 0.35

def regions(bmp):
    lab, n = ndimage.label(~bmp)
    sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, n+1))
    return lab, n, sizes
def snap(bmp, fx, fy):
    lab, n, sizes = regions(bmp); big = int(np.argmax(sizes)) + 1
    gx, gy = int(fx*GW), int(fy*GH)
    if 0 <= gx < GW and 0 <= gy < GH and lab[gy, gx] == big: return ((gx+0.5)*CW, (gy+0.5)*CH, 0.0)
    ys, xs = np.where(lab == big)
    d = np.sqrt((xs-gx)**2 + (ys-gy)**2); i = int(np.argmin(d))
    return ((xs[i]+0.5)*CW, (ys[i]+0.5)*CH, float(d[i]))

# ---- crossings ----
cross = {
 'upper': {'cx': 1438, 'y': 566, 'span': 90, 'sprite': 's1_q48'},
 'mid':   {'cx': 1400, 'y': 1000, 'span': 172, 'sprite': 's1_q47'},
 'lower': {'cx': 1860, 'y': 1224, 'span': 209, 'sprite': 's1_q49'},
}
for c in cross.values():
    c['w'] = max(250, c['span'] + 160)
    c['hl'] = c['span']/2 + 75
    gx0 = max(0, int((c['cx']-c['hl'])/CW)); gx1 = min(GW-1, int((c['cx']+c['hl'])/CW))
    gy0 = max(0, int((c['y']-42)/CH)); gy1 = min(GH-1, int((c['y']+42)/CH))
    for gy in range(gy0, gy1+1):
        for gx in range(gx0, gx1+1):
            px, py = (gx+0.5)*CW, (gy+0.5)*CH
            if abs(px - c['cx']) <= c['hl'] and abs(py - c['y']) <= 42: grid[gy, gx] = False
lab, n, sizes = regions(grid); big = int(np.argmax(sizes)) + 1
pockets = (~grid) & (lab != big)
grid[pockets] = True
print('grid after bridges+pockets: blocked', int(grid.sum()), 'pockets blocked', int(pockets.sum()))
PTS = {'safe': (0.485, 0.881), 'elite': (0.035, 0.044), 'boss': (0.945, 0.056), 'portal': (0.565, 0.344),
       'west': (0.03, 0.5), 'ne': (0.97, 0.22), 'se': (0.97, 0.78), 'south': (0.5, 0.97)}
snapped = {}
for k, (fx, fy) in PTS.items():
    x, y, d = snap(grid, fx, fy); snapped[k] = (x, y)
    print(f'{k}: -> ({x:.0f},{y:.0f}) snap {d:.1f} cells')

# ---- routes (polylines through bridge centers) ----
B = {k: (v['cx'], v['y']) for k, v in cross.items()}
routes = [
 [snapped['safe'], B['mid'], snapped['portal']],
 [snapped['portal'], B['upper'], snapped['boss']],
 [snapped['west'], B['mid'], snapped['portal']],
 [snapped['safe'], snapped['south']],
 [snapped['portal'], B['lower'], snapped['se']],
 [snapped['safe'], snapped['elite']],
 [snapped['boss'], snapped['ne']],
 [snapped['safe'], B['lower'], snapped['se']],
]
def dist_to_routes(x, y):
    d = 1e9
    for line in routes:
        for (x1, y1), (x2, y2) in zip(line, line[1:]):
            vx, vy = x2-x1, y2-y1
            t = max(0, min(1, ((x-x1)*vx + (y-y1)*vy) / max(1, vx*vx + vy*vy)))
            d = min(d, math.hypot(x - (x1 + t*vx), y - (y1 + t*vy)))
    return d
def land_ok(x, y, r=0):
    gx, gy = int(x/CW), int(y/CH)
    if not (0 <= gx < GW and 0 <= gy < GH) or grid[gy, gx]: return False
    return True

man2 = {p['name']: p for p in json.load(open('sheetprops2_manifest.json'))}
def load_sprite(name):
    return Image.open(f'sheetprops2/{name}.png')

placements = []   # {sprite, cx, by (base y), w, h, kind}
def try_place(sprite, cx, by, w, h, kind, route_clear=70):
    x0, y0 = cx - w/2, by - h
    if x0 < 8 or y0 < 8 or x0 + w > W-8 or by > H-8: return False
    if not land_ok(cx, by - 4): return False
    if dist_to_routes(cx, by) < route_clear: return False
    for (kx, ky) in snapped.values():
        if math.hypot(cx-kx, by-ky) < 105: return False
    for c in cross.values():
        if abs(cx - c['cx']) < c['w']/2 + 46 and abs(by - c['y']) < 120: return False
    for p in placements:
        if abs(cx - p['cx']) < (w + p['w'])/2 + 12 and abs(by - p['by']) < (h + p['h'])/2 + 8: return False
    placements.append({'sprite': sprite, 'cx': float(cx), 'by': float(by), 'w': float(w), 'h': float(h), 'kind': kind})
    return True

# landmarks first (bypass route clearance via direct append with checks)
def force_place(sprite, cx, by, w, h, kind):
    placements.append({'sprite': sprite, 'cx': float(cx), 'by': float(by), 'w': float(w), 'h': float(h), 'kind': kind})
bx, byy = snapped['boss']
force_place('s1_q31', bx - 90, byy + 66, 300, 300*130/184, 'cave')
ex, ey = snapped['elite']
force_place('s1_q33', ex + 130, ey + 40, 165, 165*61/93, 'cave')
force_place('s1_q32', 1150, 1560, 215, 215*110/144, 'rock')
force_place('s1_q23', 1700, 905, 76, 76*55/64, 'chest')
force_place('s1_q20', 1150, 955, 62, 62*94/67, 'sign')
force_place('s1_q21', 1690, 640, 56, 56*82/60, 'sign')

PINES = ['s1_q00','s1_q01','s1_q02','s1_q04','s2_q00','s1_q05','s2_q01','s2_q02']
BARES = ['s1_q06','s1_q07','s1_q09','s1_q10','s1_q12']
SNOWT = ['s2_q05','s2_q06','s2_q07','s1_q13','s1_q15']
ROCKS = ['s1_q24','s1_q26','s1_q28','s1_q29','s1_q30','s2_q12','s2_q13','s2_q15','s1_q25']
CRYS = ['s1_q34','s1_q35','s2_q20','s1_q36','s2_q21','s1_q37']
GRASS = ['s1_q17','s2_q08','s2_q09','s1_q19']
def scatter(pool, count, smin, smax, kind, tries=400, route_clear=70):
    got = 0
    for _ in range(tries):
        if got >= count: break
        cx = rng.uniform(90, W-90); by = rng.uniform(160, H-40)
        h = rng.uniform(smin, smax)
        sp = pool[rng.integers(len(pool))]
        m = man2[sp]; w = h * m['w'] / m['h']
        if try_place(sp, cx, by, w, h, kind, route_clear): got += 1
    return got
def grove(pool, count_each, smin, smax, kind):
    got = 0
    for _ in range(300):
        if got >= count_each: break
        ccx = rng.uniform(200, W-200); cby = rng.uniform(260, H-80)
        k = rng.integers(3, 6)
        for _ in range(k):
            if got >= count_each: break
            cx = ccx + rng.normal(0, 95); by = cby + rng.normal(0, 55)
            h = rng.uniform(smin, smax)
            sp = pool[rng.integers(len(pool))]
            m = man2[sp]; w = h * m['w'] / m['h']
            if try_place(sp, cx, by, w, h, kind): got += 1
    return got
n_grove = grove(PINES + BARES, 30, 140, 205, 'tree')
n_rock = grove(ROCKS, 15, 62, 118, 'rock')
n_crys = grove(CRYS, 9, 66, 122, 'crystal')
n_snow = scatter(SNOWT, 7, 84, 128, 'bush')
n_single = scatter(PINES + BARES + ROCKS, 14, 80, 150, 'mix')
n_grass = scatter(GRASS, 12, 34, 54, 'grass', route_clear=26)
print('placed: grove trees', n_grove, 'rocks', n_rock, 'crystals', n_crys, 'bushes', n_snow, 'singles', n_single, 'grass', n_grass, 'total placements', len(placements))
json.dump({'placements': placements, 'cross': cross, 'snapped': snapped}, open('out3/layout.json', 'w'), indent=1)
np.save('out3/grid_layout.npy', grid)
# preview
prev = bg.copy(); d = ImageDraw.Draw(prev)
for (x1, y1), (x2, y2) in [(a, b) for line in routes for a, b in zip(line, line[1:])]:
    d.line([x1, y1, x2, y2], fill=(255, 80, 80), width=3)
for p in placements:
    sp = load_sprite(p['sprite']).resize((int(p['w']), int(p['h'])))
    prev.paste(sp, (int(p['cx']-p['w']/2), int(p['by']-p['h'])), sp)
for name, c in cross.items():
    sp = load_sprite(c['sprite'])
    h = c['w'] * sp.size[1] / sp.size[0]
    sp = sp.resize((int(c['w']), int(h)))
    prev.paste(sp, (int(c['cx']-c['w']/2), int(c['y']-h/2)), sp)
prev.resize((1402, 1122)).save('out3/preview_layout.png')
print('preview saved')
