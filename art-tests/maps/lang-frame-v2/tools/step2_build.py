"""Làng Khởi Đầu on frame v1: place Codex assets, shadows, collision, zones, previews -> art-tests/maps/lang-frame-v1"""
import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'; CORE = 'art-tests/map-asset-core-v1'
OUT = REPO + '/art-tests/maps/lang-frame-v2'; os.makedirs(OUT + '/shadows', exist_ok=True)
W, H, CELL = 3864, 2576, 28; GW, GH = W // CELL, H // CELL
cls = np.load('cls.npy'); ground = Image.open('ground.png').convert('RGB')
rng = np.random.default_rng(7)
TREES_V2 = 'art-tests/map-asset-trees-v2'
def meta(a):
    if a in ('tree_cluster', 'tree_pine_bright', 'tree_bush_wide', 'tree_round_small', 'tree_pine_snow'): p = TREES_V2 + '/' + a
    else:
        p = {'tree_oak': 'vegetation/oak', 'tree_pine': 'vegetation/pine', 'tree_birch': 'vegetation/birch'}.get(a, None)
        if p is None: p = ('buildings/' if a in ('thatch_cottage', 'red_timber_house', 'blue_stone_house', 'orange_inn', 'wood_hut') else 'rocks/') + a
        p = CORE + '/' + p
    return p, json.load(open('%s/%s/metadata.json' % (REPO, p)))
# ---------------- placements
FX, FY = 3864 / 2800 * 2800 / 2800 * 1.38, 1.3731      # world v1 (2800x1876) -> v2 (3864x2576)
sc = lambda b: (round(b[0] * 1.38), round(b[1] * FY), round(b[2] * 1.38), round(b[3] * FY))
BRIDGE = sc((2395, 875, 2625, 1012))
PADS = {pid: (sc(b), a, d) for pid, (b, a, d) in {
    'P1': ((700, 320, 1110, 520), 'orange_inn', 320), 'P2': ((1420, 320, 1840, 530), 'red_timber_house', 320),
    'P3': ((356, 690, 644, 940), 'wood_hut', 320), 'P4': ((1880, 690, 2150, 940), 'thatch_cottage', 320),
    'P5': ((570, 1116, 970, 1320), 'blue_stone_house', 320), 'P6': ((1540, 1116, 1930, 1330), 'orange_inn', 320)}.items()}
ZONES = {'start': [1725, 2140], 'safe': {'x': 1725, 'y': 1126, 'r': 360}, 'portal_south_gate': [1725, 2470],
         'npc': [[1532, 1016], [1918, 1016], [1532, 1243], [1918, 1243]]}
objs = []
def place(asset, ax, ay, disp, oid):
    p, md = meta(asset); sw, sh = md['sizePx']; k = disp / sw
    o = dict(id=oid, asset=asset, folder=p, anchor=[round(ax), round(ay)], display=[round(sw * k), round(sh * k)], k=k, md=md)
    o['x0'], o['y0'] = ax - md['anchorPx'][0] * k, ay - md['anchorPx'][1] * k
    tw = lambda poly: [[round(o['x0'] + u * k, 1), round(o['y0'] + v * k, 1)] for u, v in poly]
    o['collision'] = [tw(pp) for pp in md['collision']['polygons']]
    o['occlusion'] = [tw(pp) for pp in md.get('occlusion', {}).get('polygons', [])]
    objs.append(o); return o
# Luna QC 2026-11-29: layout frozen; house display per pad (anchors unchanged)
HOUSE_DISP = {'P1': 460, 'P2': 460, 'P3': 320, 'P4': 320, 'P5': 440, 'P6': 350}
FIXED = json.load(open('v2_layout_frozen.json', encoding='utf-8'))['objects']
for f in FIXED:
    if f['id'].startswith('house_'):
        place(f['asset'], f['anchor'][0], f['anchor'][1], HOUSE_DISP[f['id'][6:]], f['id'])
def raster(polys):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for pp in polys: d.polygon([tuple(v) for v in pp], fill=255)
    return np.array(m) > 0
house_box = np.zeros((H, W), bool)
for o in objs: house_box[max(0, int(o['y0'] + 0.08 * o['display'][1])):int(o['anchor'][1] + 10), max(0, int(o['x0'] + 0.04 * o['display'][0])):int(o['x0'] + 0.96 * o['display'][0])] = True
grass = cls == 0; tan = cls == 1; water = cls == 2; rock = cls == 3
gate_corr = np.zeros((H, W), bool); gate_corr[1990:H, 1450:2010] = True
plaza_keep = np.zeros((H, W), bool); plaza_keep[770:1510, 1190:2290] = True
yy, xx = np.ogrid[:H, :W]
for (zx, zy) in [ZONES['start'], ZONES['portal_south_gate']] + ZONES['npc']: plaza_keep |= (xx - zx) ** 2 + (yy - zy) ** 2 < 200 ** 2
bridge_m = np.zeros((H, W), bool); bridge_m[BRIDGE[1]:BRIDGE[3], BRIDGE[0]:BRIDGE[2]] = True
grass_far = ndi.distance_transform_edt(grass) ; tan_d = ndi.distance_transform_edt(~tan)
# ---------------- trees / rocks: frozen positions from the QC'd v2 layout
trunks = [f for f in FIXED if f['asset'].startswith('tree')]; rocks = [f for f in FIXED if f['asset'].startswith('rock')]
# Luna: mix the 4 temperate v2 trees into the existing tree slots 1:1 (same anchor/trunk standard, display 256); no snow pine
SWAP = {'tree_oak': ['tree_cluster', 'tree_round_small'], 'tree_pine': ['tree_pine_bright'], 'tree_birch': ['tree_round_small', 'tree_bush_wide']}
swapped = {}; BROAD = ['tree_cluster', 'tree_round_small', 'tree_bush_wide']; nb = 0
for i, f in enumerate(sorted(trunks, key=lambda q: q['id'])):
    a = f['asset']
    if True:                                          # Luna 2026-11-29: v2 is the village's only tree set (core-v1 trees off-tone)
        if a == 'tree_pine': a = 'tree_pine_bright'
        else: a = BROAD[nb % 3]; nb += 1
        swapped[f['id']] = (f['asset'], a)
    place(a, f['anchor'][0], f['anchor'][1], f['display'][0], f['id'])
for f in rocks: place(f['asset'], f['anchor'][0], f['anchor'][1], f['display'][0], f['id'])
from collections import Counter
print('tree mix:', Counter(o['asset'] for o in objs if o['asset'].startswith('tree')), 'swapped', len(swapped))
# overlap check: bigger houses vs tree canopies / rocks
hb = {o['id']: (o['x0'] + 0.06 * o['display'][0], o['y0'] + 0.08 * o['display'][1], o['x0'] + 0.94 * o['display'][0], o['anchor'][1] + 10) for o in objs if o['id'].startswith('house')}
clash = []
for o in objs:
    if o['id'].startswith('house'): continue
    ax, ay = o['anchor']; w = o['display'][0]
    ob = (ax - 0.42 * w, ay - 0.86 * w, ax + 0.42 * w, ay) if o['asset'].startswith('tree') else (ax - 0.4 * w, ay - 0.5 * w, ax + 0.4 * w, ay)
    for hid, h in hb.items():
        if ob[0] < h[2] and ob[2] > h[0] and ob[1] < h[3] and ob[3] > h[1]: clash.append((hid, o['id']))
print('house/object overlaps:', clash)
pad_fit = {}
for pid, (box, asset, _) in PADS.items():
    o = [q for q in objs if q['id'] == 'house_' + pid][0]
    body = [p for p in o['collision'][0]]; xs = [p[0] for p in body]
    pad_fit[pid] = dict(pad_w=box[2] - box[0], house_disp=o['display'][0], foundation_w=round(max(xs) - min(xs)), foundation_in_pad=bool(min(xs) >= box[0] - 4 and max(xs) <= box[2] + 4), roof_w_over_pad=round(o['display'][0] * 0.94 / (box[2] - box[0]), 2))
print('pad fit:', pad_fit)
# ---------------- shadows for houses and rocks (light from upper-left -> shadow falls to lower-right); trees use Codex shadow.png
def make_shadow(o):
    p = '%s/%s/' % (REPO, o['folder'])
    sil = Image.open(p + ('assembled.png' if os.path.exists(p + 'assembled.png') else 'sprite.png')).convert('RGBA').resize(tuple(o['display']), Image.LANCZOS)
    a = np.array(sil)[..., 3].astype(np.float32) / 255
    w, h = o['display']; by = o['anchor'][1] - o['y0']
    pad = int(0.9 * w); out = np.zeros((h + pad, w + pad), np.float32)
    ys, xs = np.nonzero(a > 0.3)
    hgt = np.clip(by - ys, 0, None)
    nx = (xs + 0.55 * hgt).astype(int); ny = (by + 0.16 * hgt).astype(int)
    ok = (nx < w + pad) & (ny < h + pad)
    np.maximum.at(out, (ny[ok], nx[ok]), 1.0)
    out = ndi.binary_closing(out > 0, iterations=3).astype(np.float32)
    out = ndi.gaussian_filter(out, 4) * 0.33
    img = np.zeros(out.shape + (4,), np.uint8); img[..., 3] = (out * 255).clip(0, 255).astype(np.uint8)
    name = 'shadows/%s_%d.png' % (o['asset'], w)
    Image.fromarray(img, 'RGBA').save(OUT + '/' + name)
    return name, [round(o['x0']), round(o['y0'])], [img.shape[1], img.shape[0]]
# ---------------- objects.json
def rel(path): return path.replace(REPO + '/', '')
entries = []
for o in objs:
    p = '%s/' % o['folder']; md = o['md']; ay = o['anchor'][1]
    parts = []
    box = lambda f: dict(file=p + f, x=round(o['x0']), y=round(o['y0']), w=o['display'][0], h=o['display'][1])
    if o['asset'].startswith('tree'):
        parts = [dict(part='shadow', layer='shadow', sortY=None, fade=None, **box('shadow.png')),
                 dict(part='trunk', layer='entity', sortY=ay, fade=None, **box('trunk.png')),
                 dict(part='canopy', layer='fg', sortY=ay, fade=0.35, **box('canopy.png'))]
    elif o['asset'].startswith('rock'):
        sn, sxy, ssz = make_shadow(o)
        parts = [dict(part='shadow', layer='shadow', file='art-tests/maps/lang-frame-v2/' + sn, x=sxy[0], y=sxy[1], w=ssz[0], h=ssz[1], sortY=None, fade=None),
                 dict(part='sprite', layer='entity', sortY=ay, fade=None, **box('sprite.png'))]
    else:
        sn, sxy, ssz = make_shadow(o)
        parts = [dict(part='shadow', layer='shadow', file='art-tests/maps/lang-frame-v2/' + sn, x=sxy[0], y=sxy[1], w=ssz[0], h=ssz[1], sortY=None, fade=None),
                 dict(part='body', layer='entity', sortY=ay, fade=None, **box('body.png')),
                 dict(part='roof', layer='fg', sortY=ay, fade=0.35, **box('roof.png'))]
    entries.append(dict(id=o['id'], asset=o['asset'], anchor=o['anchor'], display=o['display'], parts=parts,
                        collision=o['collision'], occlusion=o['occlusion']))
# ---------------- collision grid
foot = raster([pp for o in objs for pp in o['collision']])
cov = lambda m: m[:GH * CELL, :GW * CELL].reshape(GH, CELL, GW, CELL).mean((1, 3))
rk = ndi.binary_opening(rock, iterations=3)
rl, rn = ndi.label(rk); rsz = ndi.sum(np.ones_like(rl), rl, range(1, rn + 1))
rock_big = np.isin(rl, 1 + np.nonzero(rsz > 6000)[0])                 # cliffs only; drop dark path outlines
GATE_POSTS = [(1505, 2230, 1580, 2385), (1885, 2230, 1960, 2385)]      # painted gate posts (world box)
for x0_, y0_, x1_, y1_ in GATE_POSTS: rock_big[y0_:y1_, x0_:x1_] |= rock[y0_:y1_, x0_:x1_]
terrain = (water | rock_big) & ~bridge_m
grid = (cov(terrain) >= 0.35) | (cov(foot) >= 0.25)
for o in objs:   # thin trunks: block the contact cell
    ax, ay = o['anchor']; grid[min(GH - 1, int(ay - 2) // CELL), int(ax) // CELL] = True
grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = True
br = (slice(BRIDGE[1] // CELL, BRIDGE[3] // CELL + 1), slice(BRIDGE[0] // CELL, BRIDGE[2] // CELL + 1))
# bridge deck walkable, its rails (top/bottom cell rows) blocked
grid[br] = False; grid[br[0].start, br[1]] = True; grid[br[0].stop - 1, br[1]] = True
lab, n = ndi.label(~grid)
start = (ZONES['start'][1] // CELL, ZONES['start'][0] // CELL)
main = lab[start]
sz = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
unreach = (~grid) & (lab != main)
grid |= unreach
lab, n = ndi.label(~grid)
def rle(g):
    rows = []
    for r in range(g.shape[0]):
        c = np.nonzero(g[r])[0]; out = []; i = 0
        while i < len(c):
            j = i
            while j + 1 < len(c) and c[j + 1] == c[j] + 1: j += 1
            out.append(str(c[i]) if i == j else '%d-%d' % (c[i], c[j])); i = j + 1
        rows.append(','.join(out))
    return rows
walk = lambda x, y: not grid[int(y) // CELL, int(x) // CELL]
zchk = {'start': walk(*ZONES['start']), 'safe_center': walk(ZONES['safe']['x'], ZONES['safe']['y']), 'portal': walk(*ZONES['portal_south_gate']),
        'npc': [walk(*p) for p in ZONES['npc']]}
json.dump(dict(map='lang_khoi_dau_frame_v2', world=[W, H], cell_px=CELL, grid=[GW, GH],
               blocked_pct=round(100 * float(grid.mean()), 1), walkable_regions=int(n), unreachable_cells_closed=int(unreach.sum()),
               grid_rle=rle(grid)), open(OUT + '/collision.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Image.fromarray(ground_arr := np.array(ground)).save(OUT + '/ground_3864x2576.webp', 'WEBP', quality=92, method=6)
json.dump(dict(map='lang_khoi_dau_frame_v2', world=[W, H], ground='art-tests/maps/lang-frame-v2/ground_3864x2576.webp',
               source_frame='art-tests/maps/frames-v1/frame_lang_khoi_dau.jpg', asset_library=[CORE, TREES_V2],
               draw_order='ground -> all shadow parts -> Y-sort(entity parts + characters by sortY / feet y; fg part of an object drawn right after its own entity part, same sortY) ',
               fade_rule='fg part fades to its fade value when a character with feet y < object anchor y is inside the object occlusion polygon',
               zones=ZONES, objects=entries), open(OUT + '/objects.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
np.save('grid.npy', grid)
print('objects', len(entries), 'trees', len(trunks), 'rocks', len(rocks), 'blocked %.1f%%' % (100 * grid.mean()), 'regions', n, 'zones', zchk)
