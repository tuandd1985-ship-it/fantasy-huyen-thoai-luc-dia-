import numpy as np, json, os
from PIL import Image, ImageFilter
from scipy import ndimage

W2 = '/home/hatch/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2'
NEW = '/home/hatch/workspace/game-danh-quai-fantasy/defringe-20261205/work/sheetprops3'
OLD = f'{W2}/sheetprops2'
OUT = '/home/hatch/workspace/game-danh-quai-fantasy/defringe-20261205/work/out34'
os.makedirs(f'{OUT}/parts', exist_ok=True)
bg = Image.open(f'{W2}/bg4_world.png').convert('RGB')
H, W = 2244, 2804
GW, GH = 100, 80; CW, CH = W/GW, H/GH
L = json.load(open('/home/hatch/workspace/game-danh-quai-fantasy/defringe-20261205/work/layout34.json'))
placements, cross = L['placements'], L['cross']
grid = np.load(f'{W2}/out3/grid_layout.npy')
# flare the bridge mouths (funnel 140px tall at the landings, tapering to the 84px corridor)
for c in cross.values():
    for gy in range(GH):
        for gx in range(GW):
            px, py = (gx+0.5)*CW, (gy+0.5)*CH
            dx = abs(px - c['cx'])
            if c['hl'] - 58 <= dx <= c['hl'] + 42 and abs(py - c['y']) <= 70:
                grid[gy, gx] = False

parts_manifest, objects = [], []
kcounter = [2001]
asset_cache = {}
def add_part(img_rgba, name):
    if name in asset_cache: return name
    fn = f'{OUT}/parts/{name}.webp'
    img_rgba.save(fn, quality=86)
    key = f'k{kcounter[0]}'; kcounter[0] += 1
    parts_manifest.append({'key': key, 'name': name, 'file': fn, 'w': img_rgba.size[0], 'h': img_rgba.size[1]})
    asset_cache[name] = name
    return name

def octagon(alpha, ox, oy):
    ys, xs = np.where(alpha > 40)
    if len(ys) < 20: return None
    cx, cy = xs.mean(), ys.mean()
    pts = []
    for k in range(8):
        a0, a1 = k*np.pi/4 - np.pi/8, k*np.pi/4 + np.pi/8
        ang = np.arctan2(ys-cy, xs-cx); rad = np.hypot(xs-cx, ys-cy)
        sel = (ang >= a0) & (ang < a1)
        if sel.any():
            i = np.argmax(np.where(sel, rad, -1))
            pts.append([int(xs[i]+ox), int(ys[i]+oy)])
    return pts if len(pts) >= 5 else None

seq = {}
def prop_parts(p):
    sp = Image.open(f"{NEW}/{p['sprite']}.png").resize((int(p['w']), int(p['h'])), Image.LANCZOS)
    a = np.asarray(sp)[..., 3]
    sp_old = Image.open(f"{OLD}/{p['sprite']}.png").resize((int(p['w']), int(p['h'])), Image.LANCZOS)
    a_fp = np.asarray(sp_old)[..., 3]  # round-33 alpha: footprints stay identical for unmoved props
    x0, y0 = int(p['cx'] - p['w']/2), int(p['by'] - p['h'])
    base = p['sprite'].replace('_', '')
    seq[base] = seq.get(base, 0) + 1
    nm = f"do_{base}_{seq[base]}"
    parts = []
    if p['h'] >= 115 and p['kind'] in ('tree', 'bush'):
        h = int(p['h']); split = int(h*0.50); ovl = int(h*0.62)
        lo = sp.crop((0, split, sp.size[0], h))
        hi = sp.crop((0, 0, sp.size[0], ovl))
        ha = np.asarray(hi).astype(np.float32)
        ramp = np.clip((ovl - np.arange(ovl)) / 8.0, 0, 1) ** 0.5
        ha[..., 3] *= ramp[:, None]
        hi = Image.fromarray(ha.astype(np.uint8))
        add_part(lo, nm + '_lo'); add_part(hi, nm + '_hi')
        parts.append([nm + '_lo', x0, y0 + split, sp.size[0], h - split, 1])
        parts.append([nm + '_hi', x0, y0, sp.size[0], ovl, 2])
        poly = octagon(a, x0, y0)
    else:
        add_part(sp, nm)
        parts.append([nm, x0, y0, sp.size[0], sp.size[1], 1])
        poly = None
    objects.append({'a': [int(p['cx']), int(p['by'])], 'p': parts, 'o': poly, 'kind': p['kind'], 'sprite': p['sprite']})
    return a_fp, x0, y0

foot_cells = set()
def add_footprint(alpha, x0, y0, kind):
    h, w = alpha.shape
    if kind == 'grass': return
    band_h = int(min(h, max(10, 0.20*h)))
    band = alpha[h-band_h:, :] > 40
    ys, xs = np.where(band)
    if len(ys) == 0: return
    cells = set()
    for yy, xx in zip(ys, xs):
        cells.add((int((y0 + h - band_h + yy)/CH), int((x0 + xx)/CW)))
    # keep only bottom 2 cell-rows
    maxr = max(r for r, _ in cells)
    for (r, c) in cells:
        if r >= maxr - 1: foot_cells.add((r, c))

for p in placements:
    a, x0, y0 = prop_parts(p)
    add_footprint(a, x0, y0, p['kind'])

# floes on the lake (layer 0 deco, no footprint)
for i, (fx, fy, fw) in enumerate([(1900, 1620, 150), (2280, 1720, 120), (2080, 1500, 100)]):
    sp = Image.open(f'{NEW}/s2_q{49+i:02d}.png')
    fh = int(fw * sp.size[1] / sp.size[0])
    sp = sp.resize((fw, fh), Image.LANCZOS)
    nm = f'do_floe_{i}'
    add_part(sp, nm)
    objects.append({'a': [fx, fy + fh], 'p': [[nm, fx - fw//2, fy, fw, fh, 0]], 'o': None, 'kind': 'floe', 'sprite': f's2_q{49+i:02d}'})

# bridges: split by column bands
def bridge_parts(name, c):
    sp0 = Image.open(f"{NEW}/{c['sprite']}.png")
    bh = int(c['w'] * sp0.size[1] / sp0.size[0])
    sp = sp0.resize((int(c['w']), bh), Image.LANCZOS)
    a = np.asarray(sp)[..., 3].astype(np.float32)
    Hh, Ww = a.shape
    deck = np.zeros_like(a); railb = np.zeros_like(a); railf = np.zeros_like(a)
    for x in range(Ww):
        col = np.where(a[:, x] > 40)[0]
        if len(col) == 0: continue
        y0, y1 = col.min(), col.max(); hh = max(1, y1 - y0)
        for y in col:
            u = (y - y0) / hh
            if u < 0.36: railb[y, x] = a[y, x]
            if 0.20 <= u <= 0.84: deck[y, x] = a[y, x]
            if u > 0.64: railf[y, x] = a[y, x]
    cx, cy = c['cx'], c['y']
    ox, oy = int(cx - c['w']/2), int(cy - bh/2)
    res = {}
    for sub, nm in ((deck, 'deck'), (railb, 'railb'), (railf, 'railf')):
        ys, xs = np.where(sub > 0)
        sx0, sx1, sy0, sy1 = int(xs.min()), int(xs.max())+1, int(ys.min()), int(ys.max())+1
        crop = sp.crop((sx0, sy0, sx1, sy1))
        ca = Image.fromarray(sub[sy0:sy1, sx0:sx1].astype(np.uint8))
        crop.putalpha(ca)
        key = f"do_br_{name}_{nm}"
        add_part(crop, key)
        res[nm] = [key, ox + sx0, oy + sy0, sx1 - sx0, sy1 - sy0]
    objects.append({'a': [int(cx), int(res['deck'][2])], 'p': [[res['deck'][0], res['deck'][1], res['deck'][2], res['deck'][3], res['deck'][4], 0],
                                                                [res['railb'][0], res['railb'][1], res['railb'][2], res['railb'][3], res['railb'][4], 1]], 'o': None, 'kind': 'bridgeA', 'sprite': name})
    objects.append({'a': [int(cx), int(res['railf'][2] + res['railf'][4])], 'p': [[res['railf'][0], res['railf'][1], res['railf'][2], res['railf'][3], res['railf'][4], 1]], 'o': None, 'kind': 'bridgeB', 'sprite': name})
for name, c in cross.items(): bridge_parts(name, c)

# final grid: footprints + pocket cleanup + verify
for (r, c) in foot_cells:
    if 0 <= r < GH and 0 <= c < GW: grid[r, c] = True
def regions(bmp):
    lab, n = ndimage.label(~bmp)
    sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, n+1))
    return lab, n, sizes
lab, n, sizes = regions(grid); big = int(np.argmax(sizes)) + 1
pockets = (~grid) & (lab != big)
grid[pockets] = True
lab, n, sizes = regions(grid)
print('final grid: blocked', int(grid.sum()), f"({grid.mean()*100:.1f}%)", 'regions', n, 'pockets blocked', int(pockets.sum()), 'footprint cells', len(foot_cells))
PTS = {'safe': (0.485, 0.881), 'elite': (0.035, 0.044), 'boss': (0.945, 0.056), 'portal': (0.565, 0.344),
       'west': (0.03, 0.5), 'ne': (0.97, 0.22), 'se': (0.97, 0.78), 'south': (0.5, 0.97)}
for k, (fx, fy) in PTS.items():
    gx, gy = int(fx*GW), int(fy*GH)
    ok = 0 <= gx < GW and 0 <= gy < GH and lab[gy, gx] == big
    if not ok:
        ys, xs = np.where(lab == big)
        d = np.sqrt((xs-gx)**2 + (ys-gy)**2).min()
        print(f'  {k}: anchor cell blocked/outside, snap {d:.1f} cells')
    else: print(f'  {k}: anchor cell IN region')
rows = []
for gy in range(GH):
    runs = []; gx = 0
    while gx < GW:
        if grid[gy, gx]:
            a0 = gx
            while gx < GW and grid[gy, gx]: gx += 1
            runs.append(str(a0) if a0 == gx-1 else f'{a0}-{gx-1}')
        else: gx += 1
    rows.append(','.join(runs))
json.dump({'grid': grid.astype(int).tolist(), 'grid_rle': rows, 'blocked_pct': round(100*grid.mean(), 1),
           'walkable_regions': int(n)}, open(f'{OUT}/newgrid.json', 'w'), indent=1)
# minimap composite
comp = bg.convert('RGBA')
for layer in (0, 1, 2):
    for o in objects:
        for p in o['p']:
            if p[5] != layer: continue
            img = Image.open(f"{OUT}/parts/{p[0]}.webp")
            if (p[3], p[4]) != img.size: img = img.resize((p[3], p[4]))
            comp.alpha_composite(img, (p[1], p[2]))
comp.convert('RGB').resize((1402, 1122), Image.LANCZOS).save(f'{OUT}/minimap_full.webp', quality=80)
import shutil; shutil.copy(f'{W2}/out3/ground.webp', f'{OUT}/ground.webp')
json.dump({'parts': parts_manifest, 'objects': objects, 'cross': cross}, open(f'{OUT}/objects.json', 'w'), indent=1)
print('objects:', len(objects), 'parts:', len(parts_manifest), 'parts bytes:', sum(os.path.getsize(p['file']) for p in parts_manifest))
print('ground bytes:', os.path.getsize(f'{OUT}/ground.webp'), 'minimap bytes:', os.path.getsize(f'{OUT}/minimap_full.webp'))
