"""lang-frame-v1 scaled x1.3 (Luna 2026-11-29): world 3640x2436, grid 130x87 @28px. Same layout as v1 (anchors x1.3),
displays x1.3, Codex metadata re-projected, shadows regenerated, reserve exits (north path, east path after bridge)
closed with trees/rocks + collision band. Only the south gate is a live portal."""
import json, os, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'; CORE = 'art-tests/map-asset-core-v1'; OUTREL = 'art-tests/maps/lang-frame-v1'
OUT = REPO + '/' + OUTREL; os.makedirs(OUT + '/shadows', exist_ok=True)
W, H, CELL = 3640, 2436, 28; GW, GH = W // CELL, H // CELL
SX, SY = 3640 / 2800, 2436 / 1876
v1 = json.load(open('v1_objects.json', encoding='utf-8'))
cls = np.load('v13/cls.npy'); grass, tan, water, rock = cls == 0, cls == 1, cls == 2, cls == 3
FOLDER = {'tree_oak': 'vegetation/oak', 'tree_pine': 'vegetation/pine', 'tree_birch': 'vegetation/birch'}
def folder(a): return FOLDER.get(a) or (('rocks/' if a.startswith('rock') else 'buildings/') + a)
objs = []
def place(asset, ax, ay, disp, oid):
    p = folder(asset); md = json.load(open('%s/%s/%s/metadata.json' % (REPO, CORE, p)))
    sw, sh = md['sizePx']; k = disp / sw
    o = dict(id=oid, asset=asset, folder=p, md=md, k=k, anchor=[round(ax), round(ay)], display=[round(sw * k), round(sh * k)])
    o['x0'], o['y0'] = ax - md['anchorPx'][0] * k, ay - md['anchorPx'][1] * k
    tw = lambda poly: [[round(o['x0'] + u * k, 1), round(o['y0'] + v * k, 1)] for u, v in poly]
    o['collision'] = [tw(pp) for pp in md['collision']['polygons']]
    o['occlusion'] = [tw(pp) for pp in md.get('occlusion', {}).get('polygons', [])]
    objs.append(o); return o
for o in v1['objects']:
    place(o['asset'], o['anchor'][0] * SX, o['anchor'][1] * SY, o['display'][0] * 1.3, o['id'])
# ---- reserve exits: close the path ends naturally (trees/rocks) + a collision band
RESERVE = {'north_path': dict(box=[1500, 0, 1760, 380], fill=[('tree_pine', 1548, 330, 1.3 * 256), ('rock_02', 1652, 300, 1.3 * 128), ('tree_pine', 1748, 352, 1.3 * 256)]),
           'east_after_bridge': dict(box=[3556, 1110, 3640, 1330], fill=[('rock_01', 3600, 1225, 1.3 * 128), ('tree_pine', 3615, 1330, 1.3 * 256)]),
           'west_path': dict(box=[0, 840, 230, 1050], fill=[('rock_02', 62, 955, 1.3 * 128), ('tree_pine', 150, 1035, 1.3 * 256)])}
for name, r in RESERVE.items():
    for i, (a, x, y, d) in enumerate(r['fill']): place(a, x, y, d, 'reserve_%s_%d' % (name, i))
# ---- shadows (houses/rocks); trees use Codex shadow.png
def make_shadow(o):
    p = '%s/%s/%s/' % (REPO, CORE, o['folder'])
    sil = Image.open(p + ('assembled.png' if os.path.exists(p + 'assembled.png') else 'sprite.png')).convert('RGBA').resize(tuple(o['display']), Image.LANCZOS)
    a = np.array(sil)[..., 3].astype(np.float32) / 255; w, h = o['display']; by = o['anchor'][1] - o['y0']
    pad = int(0.9 * w); out = np.zeros((h + pad, w + pad), np.float32)
    ys, xs = np.nonzero(a > 0.3); hgt = np.clip(by - ys, 0, None)
    nx = (xs + 0.55 * hgt).astype(int); ny = (by + 0.16 * hgt).astype(int); ok = (nx < w + pad) & (ny < h + pad)
    np.maximum.at(out, (ny[ok], nx[ok]), 1.0)
    out = ndi.gaussian_filter(ndi.binary_closing(out > 0, iterations=3).astype(np.float32), 5) * 0.33
    img = np.zeros(out.shape + (4,), np.uint8); img[..., 3] = (out * 255).clip(0, 255).astype(np.uint8)
    name = 'shadows/%s_%d.png' % (o['asset'], w); Image.fromarray(img, 'RGBA').save(OUT + '/' + name)
    return OUTREL + '/' + name, img.shape[1], img.shape[0]
entries = []
for o in objs:
    p = '%s/%s/' % (CORE, o['folder']); ay = o['anchor'][1]
    box = lambda f: dict(file=p + f, x=round(o['x0']), y=round(o['y0']), w=o['display'][0], h=o['display'][1])
    if o['asset'].startswith('tree'):
        parts = [dict(part='shadow', layer='shadow', sortY=None, fade=None, **box('shadow.png')),
                 dict(part='trunk', layer='entity', sortY=ay, fade=None, **box('trunk.png')),
                 dict(part='canopy', layer='fg', sortY=ay, fade=0.35, **box('canopy.png'))]
    else:
        sf, sw_, sh_ = make_shadow(o)
        sh = dict(part='shadow', layer='shadow', file=sf, x=round(o['x0']), y=round(o['y0']), w=sw_, h=sh_, sortY=None, fade=None)
        parts = [sh, dict(part='sprite', layer='entity', sortY=ay, fade=None, **box('sprite.png'))] if o['asset'].startswith('rock') else \
                [sh, dict(part='body', layer='entity', sortY=ay, fade=None, **box('body.png')), dict(part='roof', layer='fg', sortY=ay, fade=0.35, **box('roof.png'))]
    entries.append(dict(id=o['id'], asset=o['asset'], anchor=o['anchor'], display=o['display'], parts=parts, collision=o['collision'], occlusion=o['occlusion']))
# ---- collision
def raster(polys):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for pp in polys: d.polygon([tuple(v) for v in pp], fill=255)
    return np.array(m) > 0
BRIDGE = (round(2395 * SX), round(875 * SY), round(2625 * SX), round(1012 * SY))
bridge_m = np.zeros((H, W), bool); bridge_m[BRIDGE[1]:BRIDGE[3], BRIDGE[0]:BRIDGE[2]] = True
rk = ndi.binary_opening(rock, iterations=3); rl, rn = ndi.label(rk); rsz = ndi.sum(np.ones_like(rl), rl, range(1, rn + 1))
rock_big = np.isin(rl, 1 + np.nonzero(rsz > 5000)[0])                       # cliffs only, not dark path outlines
GATE_POSTS = [(1425, 2150, 1495, 2300), (1785, 2150, 1855, 2300)]
for a_, b_, c_, d_ in GATE_POSTS: rock_big[b_:d_, a_:c_] |= rock[b_:d_, a_:c_]
terrain = (water | rock_big) & ~bridge_m
foot = raster([pp for o in objs for pp in o['collision']])
cov = lambda m: m[:GH * CELL, :GW * CELL].reshape(GH, CELL, GW, CELL).mean((1, 3))
grid = (cov(terrain) >= 0.35) | (cov(foot) >= 0.25)
for o in objs: grid[min(GH - 1, int(o['anchor'][1] - 2) // CELL), int(o['anchor'][0]) // CELL] = True
for r in RESERVE.values():
    x0, y0, x1, y1 = r['box']; grid[y0 // CELL:(y1 - 1) // CELL + 1, x0 // CELL:min(GW, (x1 - 1) // CELL + 1)] = True
grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = True
GATE_COLS = (1495 // CELL, 1785 // CELL)                       # south gate corridor between the posts = the live exit
grid[82:, :GATE_COLS[0]] = True; grid[82:, GATE_COLS[1] + 1:] = True   # strip outside the south cliffs is off-limits
grid[-1, GATE_COLS[0]:GATE_COLS[1] + 1] = False                 # gate corridor reaches the map edge (portal side)
br = (slice(BRIDGE[1] // CELL, BRIDGE[3] // CELL + 1), slice(BRIDGE[0] // CELL, BRIDGE[2] // CELL + 1))
grid[br] = False; grid[br[0].start, br[1]] = True; grid[br[0].stop - 1, br[1]] = True
ZONES = {'start': [round(1250 * SX), round(1560 * SY)], 'safe': {'x': round(1250 * SX), 'y': round(820 * SY), 'r': round(260 * 1.3)},
         'portal_south_gate': {'x': round(1250 * SX), 'y': round(1800 * SY), 'to': 'thao_nguyen_1', 'active': True},
         'npc': [[round(x * SX), round(y * SY)] for x, y in [[1110, 740], [1390, 740], [1110, 905], [1390, 905]]],
         'reserve_exits': {k: dict(box=v['box'], active=False, note='lối dự trữ: mở thành cổng sang map kề khi ghép xong các khung thảo nguyên') for k, v in RESERVE.items()}}
# south gate path must reach the bottom edge cell for the portal: open the border cells of the gate corridor
gx0, gx1 = GATE_COLS
lab, n = ndi.label(~grid); main = lab[ZONES['start'][1] // CELL, ZONES['start'][0] // CELL]
unreach = (~grid) & (lab != main); grid |= unreach; lab, n = ndi.label(~grid)
walk = lambda x, y: not grid[int(y) // CELL, int(x) // CELL]
zchk = dict(start=walk(*ZONES['start']), safe=walk(ZONES['safe']['x'], ZONES['safe']['y']), portal=walk(ZONES['portal_south_gate']['x'], ZONES['portal_south_gate']['y']),
            npc=[walk(*p) for p in ZONES['npc']])
# dead-end check: walkable cells touching the outer ring (row/col 1 or last-1) except at the south gate
ring = np.zeros_like(grid); ring[1, :] = ring[-2, :] = ring[:, 1] = ring[:, -2] = True
edge_open = [(int(r), int(c)) for r, c in np.argwhere(ring & ~grid) if not (r == GH - 2 and gx0 <= c <= gx1)]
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
Image.open('v13/ground.png').save(OUT + '/ground_3640x2436.webp', 'WEBP', quality=92, method=6)
for f in ('ground_2800x1876.webp', 'composite_2800x1876.jpg'):
    if os.path.exists(OUT + '/' + f): os.remove(OUT + '/' + f)
json.dump(dict(map='lang_khoi_dau_frame_v1', world=[W, H], cell_px=CELL, grid=[GW, GH], blocked_pct=round(100 * float(grid.mean()), 1),
               walkable_regions=int(n), grid_rle=rle(grid)), open(OUT + '/collision.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(dict(map='lang_khoi_dau_frame_v1', world=[W, H], scale_from_v1_2800=1.3, ground=OUTREL + '/ground_3640x2436.webp',
               source_frame='art-tests/maps/frames-v1/frame_lang_khoi_dau.jpg', asset_library=CORE, hero_display_h=105,
               draw_order='ground -> all shadow parts -> Y-sort(entity parts + characters by sortY / feet y); fg part drawn right after its own entity part (same sortY)',
               fade_rule='fg part fades to its fade value when a character with feet y < object anchor y is inside the object occlusion polygon',
               zones=ZONES, objects=entries), open(OUT + '/objects.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('objects', len(entries), 'blocked %.1f%%' % (100 * grid.mean()), 'regions', n, 'zones', zchk, 'edge-open cells (dead ends)', edge_open[:12], len(edge_open))
