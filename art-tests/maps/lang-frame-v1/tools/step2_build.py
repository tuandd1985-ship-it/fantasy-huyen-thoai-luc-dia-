"""Làng Khởi Đầu on frame v1: place Codex assets, shadows, collision, zones, previews -> art-tests/maps/lang-frame-v1"""
import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'; CORE = 'art-tests/map-asset-core-v1'
OUT = REPO + '/art-tests/maps/lang-frame-v1'; os.makedirs(OUT + '/shadows', exist_ok=True)
W, H, CELL = 2800, 1876, 28; GW, GH = W // CELL, H // CELL
cls = np.load('cls.npy'); ground = Image.open('ground.png').convert('RGB')
rng = np.random.default_rng(7)
def meta(a):
    p = {'tree_oak': 'vegetation/oak', 'tree_pine': 'vegetation/pine', 'tree_birch': 'vegetation/birch'}.get(a, None)
    if p is None: p = ('buildings/' if a in ('thatch_cottage', 'red_timber_house', 'blue_stone_house', 'orange_inn', 'wood_hut') else 'rocks/') + a
    return p, json.load(open('%s/%s/%s/metadata.json' % (REPO, CORE, p)))
# ---------------- placements
BRIDGE = (2395, 875, 2625, 1012)                    # painted wooden bridge in the frame (world box)
PADS = {  # pad box (world) -> house, display size
    'P1': ((700, 320, 1110, 520), 'orange_inn', 416), 'P2': ((1420, 320, 1840, 530), 'red_timber_house', 416),
    'P3': ((356, 690, 644, 940), 'wood_hut', 384), 'P4': ((1880, 690, 2150, 940), 'thatch_cottage', 384),
    'P5': ((570, 1116, 970, 1320), 'blue_stone_house', 416), 'P6': ((1540, 1116, 1930, 1330), 'orange_inn', 416)}
objs = []
def place(asset, ax, ay, disp, oid):
    p, md = meta(asset); sw, sh = md['sizePx']; k = disp / sw
    o = dict(id=oid, asset=asset, folder=p, anchor=[round(ax), round(ay)], display=[round(sw * k), round(sh * k)], k=k, md=md)
    o['x0'], o['y0'] = ax - md['anchorPx'][0] * k, ay - md['anchorPx'][1] * k
    tw = lambda poly: [[round(o['x0'] + u * k, 1), round(o['y0'] + v * k, 1)] for u, v in poly]
    o['collision'] = [tw(pp) for pp in md['collision']['polygons']]
    o['occlusion'] = [tw(pp) for pp in md.get('occlusion', {}).get('polygons', [])]
    objs.append(o); return o
for pid, (box, asset, disp) in PADS.items():
    x0, y0, x1, y1 = box
    place(asset, (x0 + x1) / 2, y1 - 22, disp, 'house_' + pid)
def raster(polys):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for pp in polys: d.polygon([tuple(v) for v in pp], fill=255)
    return np.array(m) > 0
house_box = np.zeros((H, W), bool)
for o in objs: house_box[max(0, int(o['y0'] + 0.08 * o['display'][1])):int(o['anchor'][1] + 10), max(0, int(o['x0'] + 0.04 * o['display'][0])):int(o['x0'] + 0.96 * o['display'][0])] = True
grass = cls == 0; tan = cls == 1; water = cls == 2; rock = cls == 3
gate_corr = np.zeros((H, W), bool); gate_corr[1450:H, 1050:1460] = True
plaza_keep = np.zeros((H, W), bool); plaza_keep[560:1100, 860:1660] = True
bridge_m = np.zeros((H, W), bool); bridge_m[BRIDGE[1]:BRIDGE[3], BRIDGE[0]:BRIDGE[2]] = True
grass_far = ndi.distance_transform_edt(grass) ; tan_d = ndi.distance_transform_edt(~tan)
# ---------------- trees (Poisson-ish scatter on grass, canopies off paths/houses/gate)
kinds = ['tree_oak'] * 4 + ['tree_pine'] * 4 + ['tree_birch'] * 3
trunks = []
cands = np.argwhere(grass_far[::8, ::8] > 18) * 8
rng.shuffle(cands)
for (y, x) in cands:
    if len(trunks) >= 34: break
    if y < 150 or y > H - 20 or x < 40 or x > W - 40: continue
    if any((x - tx) ** 2 + (y - ty) ** 2 < 175 ** 2 for tx, ty, _ in trunks): continue
    s = rng.uniform(0.9, 1.15); disp = 256 * s
    cx0, cx1, cy0, cy1 = int(x - 0.42 * disp), int(x + 0.42 * disp), int(y - 0.86 * disp), int(y - 0.3 * disp)
    cx0c, cy0c = max(0, cx0), max(0, cy0)
    reg = (slice(cy0c, min(H, cy1)), slice(cx0c, min(W, cx1)))
    if (house_box[reg].any() or gate_corr[reg].any() or plaza_keep[reg].any() or bridge_m[reg].any()): continue
    if tan[reg].mean() > 0.12 or water[reg].mean() > 0.10: continue
    if house_box[max(0, y - 40):y + 80, max(0, x - 90):x + 90].any(): continue
    trunks.append((x, y, s))
trunks.sort(key=lambda t: t[1])
for i, (x, y, s) in enumerate(trunks):
    kind = kinds[rng.integers(len(kinds))]
    place(kind, x, y, round(256 * s), 'tree_%02d' % i)
# rocks: on grass near cliffs / river banks
rock_near = ndi.binary_dilation(rock | water, iterations=26) & ~ndi.binary_dilation(rock | water, iterations=10) & grass
rc = np.argwhere(rock_near[::10, ::10]) * 10; rng.shuffle(rc); rocks = []
for (y, x) in rc:
    if len(rocks) >= 9: break
    if any((x - a) ** 2 + (y - b) ** 2 < 160 ** 2 for a, b in rocks + [(t[0], t[1]) for t in trunks]): continue
    if house_box[max(0, y - 80):y + 20, max(0, x - 70):x + 70].any() or gate_corr[y, x] or bridge_m[max(0, y - 60):y + 60, max(0, x - 120):x + 120].any(): continue
    if tan[max(0, y - 60):y + 10, max(0, x - 60):x + 60].mean() > 0.05: continue
    rocks.append((x, y))
for i, (x, y) in enumerate(rocks): place(['rock_01', 'rock_02', 'rock_03'][i % 3], x, y, int(rng.uniform(112, 150)), 'rock_%02d' % i)
# ---------------- shadows for houses and rocks (light from upper-left -> shadow falls to lower-right); trees use Codex shadow.png
def make_shadow(o):
    p = '%s/%s/%s/' % (REPO, CORE, o['folder'])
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
    p = '%s/%s/' % (CORE, o['folder']); md = o['md']; ay = o['anchor'][1]
    parts = []
    box = lambda f: dict(file=p + f, x=round(o['x0']), y=round(o['y0']), w=o['display'][0], h=o['display'][1])
    if o['asset'].startswith('tree'):
        parts = [dict(part='shadow', layer='shadow', sortY=None, fade=None, **box('shadow.png')),
                 dict(part='trunk', layer='entity', sortY=ay, fade=None, **box('trunk.png')),
                 dict(part='canopy', layer='fg', sortY=ay, fade=0.35, **box('canopy.png'))]
    elif o['asset'].startswith('rock'):
        sn, sxy, ssz = make_shadow(o)
        parts = [dict(part='shadow', layer='shadow', file='art-tests/maps/lang-frame-v1/' + sn, x=sxy[0], y=sxy[1], w=ssz[0], h=ssz[1], sortY=None, fade=None),
                 dict(part='sprite', layer='entity', sortY=ay, fade=None, **box('sprite.png'))]
    else:
        sn, sxy, ssz = make_shadow(o)
        parts = [dict(part='shadow', layer='shadow', file='art-tests/maps/lang-frame-v1/' + sn, x=sxy[0], y=sxy[1], w=ssz[0], h=ssz[1], sortY=None, fade=None),
                 dict(part='body', layer='entity', sortY=ay, fade=None, **box('body.png')),
                 dict(part='roof', layer='fg', sortY=ay, fade=0.35, **box('roof.png'))]
    entries.append(dict(id=o['id'], asset=o['asset'], anchor=o['anchor'], display=o['display'], parts=parts,
                        collision=o['collision'], occlusion=o['occlusion']))
# ---------------- collision grid
foot = raster([pp for o in objs for pp in o['collision']])
cov = lambda m: m[:GH * CELL, :GW * CELL].reshape(GH, CELL, GW, CELL).mean((1, 3))
terrain = (water | rock) & ~bridge_m
grid = (cov(terrain) >= 0.35) | (cov(foot) >= 0.25)
for o in objs:   # thin trunks: block the contact cell
    ax, ay = o['anchor']; grid[min(GH - 1, int(ay - 2) // CELL), int(ax) // CELL] = True
grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = True
br = (slice(BRIDGE[1] // CELL, BRIDGE[3] // CELL + 1), slice(BRIDGE[0] // CELL, BRIDGE[2] // CELL + 1))
# bridge deck walkable, its rails (top/bottom cell rows) blocked
grid[br] = False; grid[br[0].start, br[1]] = True; grid[br[0].stop - 1, br[1]] = True
lab, n = ndi.label(~grid)
start = (1600 // CELL, 1250 // CELL)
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
ZONES = {'start': [1250, 1560], 'safe': {'x': 1250, 'y': 820, 'r': 260},
         'portal_south_gate': [1250, 1800],
         'npc': [[1110, 740], [1390, 740], [1110, 905], [1390, 905]]}
zchk = {'start': walk(*ZONES['start']), 'safe_center': walk(1250, 820), 'portal': walk(*ZONES['portal_south_gate']),
        'npc': [walk(*p) for p in ZONES['npc']]}
json.dump(dict(map='lang_khoi_dau_frame_v1', world=[W, H], cell_px=CELL, grid=[GW, GH],
               blocked_pct=round(100 * float(grid.mean()), 1), walkable_regions=int(n), unreachable_cells_closed=int(unreach.sum()),
               grid_rle=rle(grid)), open(OUT + '/collision.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
Image.fromarray(ground_arr := np.array(ground)).save(OUT + '/ground_2800x1876.webp', 'WEBP', quality=92, method=6)
json.dump(dict(map='lang_khoi_dau_frame_v1', world=[W, H], ground='art-tests/maps/lang-frame-v1/ground_2800x1876.webp',
               source_frame='art-tests/maps/frames-v1/frame_lang_khoi_dau.jpg', asset_library=CORE,
               draw_order='ground -> all shadow parts -> Y-sort(entity parts + characters by sortY / feet y; fg part of an object drawn right after its own entity part, same sortY) ',
               fade_rule='fg part fades to its fade value when a character with feet y < object anchor y is inside the object occlusion polygon',
               zones=ZONES, objects=entries), open(OUT + '/objects.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
np.save('grid.npy', grid)
print('objects', len(entries), 'trees', len(trunks), 'rocks', len(rocks), 'blocked %.1f%%' % (100 * grid.mean()), 'regions', n, 'zones', zchk)
