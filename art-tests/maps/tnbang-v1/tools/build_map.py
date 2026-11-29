"""Build one hunting map from a frame (village recipe, Luna/Do approved 2026-11-29).
python build_map.py <map_id>   (config in CONFIGS below)
ground: Upscayl ultramix x4 -> world (~x3 frame, multiple of 28); terrain classes; path ends at the map edge = exits;
objects (trees/rocks) on free ground away from paths/exits; collision (water, cliffs, footprints, border, single region);
zones (safe, portals at path ends with landing points + no-spawn r 120); objects.json / collision.json / previews / report data."""
import json, os, sys, numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'; CORE = 'art-tests/map-asset-core-v1'; TREES_V2 = 'art-tests/map-asset-trees-v2'
CELL = 28
CONFIGS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'configs.json'), encoding='utf-8'))
mid = sys.argv[1]; C = CONFIGS[mid]
OUTREL = 'art-tests/maps/%s-v1' % mid; OUT = REPO + '/' + OUTREL; os.makedirs(OUT + '/shadows', exist_ok=True); os.makedirs(OUT + '/tools', exist_ok=True)
fw, fh = Image.open(C['frame_file']).size
GW, GH = round(fw * 3 / CELL), round(fh * 3 / CELL); W, H = GW * CELL, GH * CELL
rng = np.random.default_rng(C.get('seed', 11))
# ---------------------------------------------------------------- ground + classes
g = np.array(Image.open(C['up4']).convert('RGB').resize((W, H), Image.LANCZOS))
hsv = cv2.cvtColor(g, cv2.COLOR_RGB2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
if C.get('blur'):
    k_ = C['blur']; s = ndi.uniform_filter(s.astype(np.float32), k_); v = ndi.uniform_filter(v.astype(np.float32), k_)
T = C['terrain']
def rng_mask(spec):
    m = np.ones((H, W), bool)
    for k, (lo, hi) in spec.items():
        a = {'h': h, 's': s, 'v': v}[k]; m &= (a >= lo) & (a <= hi)
    return m
classes = ['floor', 'path', 'water', 'rock']           # floor = open ground (grass / snow / cave floor), path = dirt / ford
masks = {k: np.zeros((H, W), bool) for k in classes}
for k in classes:
    for spec in T.get(k, []): masks[k] |= rng_mask(spec)
cls = np.full((H, W), 3, np.uint8)
for i, k in enumerate(['floor', 'path', 'water']): cls[masks[k] & (cls == 3)] = i
oh = np.stack([ndi.uniform_filter((cls == k).astype(np.float32), 9) for k in range(4)], -1); cls = oh.argmax(-1).astype(np.uint8)
floor, path, water, rock = cls == 0, cls == 1, cls == 2, cls == 3
for x0, y0, x1, y1, k in C.get('paint', []):           # manual class fixes in world px (e.g. a ford) - listed in REPORT
    cls[y0:y1, x0:x1] = classes.index(k)
floor, path, water, rock = cls == 0, cls == 1, cls == 2, cls == 3
rk = ndi.binary_opening(rock, iterations=C.get('cliff_open', 8)); rl, rn = ndi.label(rk); rsz = ndi.sum(np.ones_like(rl), rl, range(1, rn + 1))
cliff = np.isin(rl, 1 + np.nonzero(rsz > C.get('cliff_min_px', 5000))[0])
wl, wn = ndi.label(ndi.binary_opening(water, iterations=2)); wsz = ndi.sum(np.ones_like(wl), wl, range(1, wn + 1))
water_b = np.isin(wl, 1 + np.nonzero(wsz > 3000)[0])
terrain = water_b | cliff
for x0, y0, x1, y1 in C.get('open_boxes', []): terrain[y0:y1, x0:x1] = False   # bridges / fords painted in the frame
BR = CORE + '/water/wood_bridge'; BRMD = json.load(open('%s/%s/metadata.json' % (REPO, BR)))
bridges = []
for bi, b in enumerate(C.get('bridges', [])):
    k = b.get('display', 384) / BRMD['sizePx'][0]; ax, ay = b['x'], b['y']
    x0b, y0b = ax - BRMD['anchorPx'][0] * k, ay - BRMD['anchorPx'][1] * k
    tw = lambda poly: [[round(x0b + u * k, 1), round(y0b + vv * k, 1)] for u, vv in poly]
    deck = tw(BRMD['walkableOverride']['polygons'][0]); rails = [tw(pp) for pp in BRMD['collision']['polygons']]
    dm = Image.new('L', (W, H), 0); ImageDraw.Draw(dm).polygon([tuple(p) for p in deck], fill=255); dm = np.array(dm) > 0
    terrain[dm] = False
    bridges.append(dict(id='bridge_%d' % bi, x0=x0b, y0=y0b, k=k, anchor=[ax, ay], w=round(BRMD['sizePx'][0] * k), h=round(BRMD['sizePx'][1] * k),
                        deck=deck, rails=rails, occ=[tw(pp) for pp in BRMD.get('occlusion', {}).get('polygons', [])]))
Image.fromarray(g).save(OUT + '/ground_%dx%d.webp' % (W, H), 'WEBP', quality=92, method=6)
dbgc = (g * 0.4 + np.array([[90, 200, 60], [230, 200, 140], [40, 120, 255], [200, 40, 40]], np.uint8)[cls] * 0.6).astype(np.uint8)
Image.fromarray(dbgc).resize((1400, round(1400 * H / W))).save(OUT + '/tools/classes_debug.jpg', quality=82)
if os.environ.get('CLS_ONLY'): sys.exit(0)
# ---------------------------------------------------------------- terrain-only walkable region (before objects)
cov = lambda m: m[:GH * CELL, :GW * CELL].reshape(GH, CELL, GW, CELL).mean((1, 3))
tgrid = cov(terrain) >= 0.35
tgrid[0, :] = tgrid[-1, :] = tgrid[:, 0] = tgrid[:, -1] = True
lab, n = ndi.label(~tgrid); sz = ndi.sum(np.ones_like(lab), lab, range(1, n + 1)); main = 1 + int(np.argmax(sz))
main_cells = lab == main
if os.environ.get('SAVE'): np.savez_compressed('dbg_%s.npz' % mid, water=water_b, floor=floor, path=path, cliff=cliff, main=main_cells); sys.exit(0)
if os.environ.get('DBG'):
    print('terrain regions', n, sorted(sz.astype(int).tolist())[-5:])
    Image.fromarray(((lab % 7) * 36).astype(np.uint8)).resize((GW * 8, GH * 8), Image.NEAREST).save('dbg_regions_%s.png' % mid)
    Image.fromarray((path_dbg := (np.isin(*[0,0]) if False else 0)) if False else np.zeros(1)) if False else None
# ---------------------------------------------------------------- exits = path touching the outer ring of the main region
pl, pn = ndi.label(ndi.binary_opening(path, iterations=2)); psz = ndi.sum(np.ones_like(pl), pl, range(1, pn + 1))
path_net = np.isin(pl, 1 + np.nonzero(psz > C.get('path_min_px', 30000))[0])     # long connected trails only (not rims / pads specks)
pc_raw = cov(path if C.get('exit_class', 'path') == 'path' else floor) > 0.3
gl_, gn_ = ndi.label(pc_raw, structure=np.ones((3, 3))); gsz = ndi.sum(np.ones_like(gl_), gl_, range(1, gn_ + 1))
keep_ids = []
for i_, sl_ in enumerate(ndi.find_objects(gl_), 1):
    if gsz[i_ - 1] < C.get('trail_min_cells', 60): continue
    hh_, ww_ = sl_[0].stop - sl_[0].start, sl_[1].stop - sl_[1].start
    fill = gsz[i_ - 1] / (hh_ * ww_)
    if fill > C.get('pad_fill', 0.35) and max(hh_, ww_) < C.get('pad_max_cells', 45): continue       # compact blob = dirt pad / clearing, not a trail
    keep_ids.append(i_)
pcov = np.isin(gl_, keep_ids)                                                  # cells of long trails (grid level, robust to outlines)
RING = C.get('exit_ring', 6)
ring = np.zeros((GH, GW), bool); ring[:RING, :] = ring[-RING:, :] = ring[:, :RING] = ring[:, -RING:] = True
ends = ring & pcov & (main_cells | ndi.binary_dilation(main_cells, iterations=1))
if os.environ.get('DBG'):
    pc_raw = cov(path if C.get('exit_class', 'path') == 'path' else floor) > 0.3
    for nm, sl in (('N', (slice(0, 4), slice(None))), ('S', (slice(-4, None), slice(None))), ('W', (slice(None), slice(0, 4))), ('E', (slice(None), slice(-4, None)))):
        print(nm, 'raw path cells', np.argwhere(pc_raw[sl]).tolist()[:12], 'net', np.argwhere(pcov[sl]).tolist()[:8], 'main', int(main_cells[sl].sum()))
    print('path comps >5000:', sorted(psz[psz > 5000].astype(int).tolist()))
if os.environ.get('DBG2'):
    r0, r1, c0, c1 = [int(v) for v in os.environ['DBG2'].split(',')]
    for r in range(r0, r1): print(r, ''.join('P' if pcov[r, c] else ('p' if pc_raw[r, c] else ('#' if tgrid[r, c] else ('.' if main_cells[r, c] else 'x'))) for c in range(c0, c1)))
if not C.get('auto_exits', True): ends[:] = False
el, en = ndi.label(ends, structure=np.ones((3, 3)))
dtp = ndi.distance_transform_edt(np.pad(pc_raw, 1, constant_values=False))[1:-1, 1:-1]     # trail half-width in cells (pads are wide)
exits = []
for i in range(1, en + 1):
    rr, cc = np.nonzero(el == i)
    if len(rr) < 3: continue
    if int(min(rr.min(), GH - 1 - rr.max(), cc.min(), GW - 1 - cc.max())) > C.get('max_edge_gap', 99): continue
    print('  cluster', i, 'cells', len(rr), 'halfwidth', round(float(dtp[rr, cc].max()), 1)) if os.environ.get('DBG') else None
    if dtp[rr, cc].max() > C.get('pad_halfwidth', 4.0): continue              # dirt pad touching the edge, not a trail
    edge_gap = int(min(rr.min(), GH - 1 - rr.max(), cc.min(), GW - 1 - cc.max()))
    # keep only the cells nearest the edge of this cluster (the trail end)
    dd = np.minimum.reduce([rr, GH - 1 - rr, cc, GW - 1 - cc]); sel = dd <= edge_gap + 1; rr, cc = rr[sel], cc[sel]
    r, c = rr.mean(), cc.mean()
    side = min((('N', r), ('S', GH - 1 - r), ('W', c), ('E', GW - 1 - c)), key=lambda t: t[1])[0]
    x, y = (c + 0.5) * CELL, (r + 0.5) * CELL
    inward = {'N': (0, 1), 'S': (0, -1), 'W': (1, 0), 'E': (-1, 0)}[side]
    # walk inward along the path to place the portal (~90 px in) and landing (~260 px in), snapped to walkable path cells
    def snap(d):
        px, py = x + inward[0] * d, y + inward[1] * d
        best = None
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                cy, cx = int(py // CELL) + dy, int(px // CELL) + dx
                if 0 <= cy < GH and 0 <= cx < GW and main_cells[cy, cx] and pcov[cy, cx]:
                    dd = dx * dx + dy * dy
                    if best is None or dd < best[0]: best = (dd, cx, cy)
        return [round((best[1] + 0.5) * CELL), round((best[2] + 0.5) * CELL)] if best else [round(px), round(py)]
    exits.append(dict(side=side, edge_px=[round(x), round(y)], portal=snap(90 if edge_gap <= 1 else 30), landing=snap(260 if edge_gap <= 1 else 200), cells=len(rr), edge_gap_cells=edge_gap))
exits.sort(key=lambda e: 'NESW'.index(e['side']) * 10000 + e['edge_px'][0] + e['edge_px'][1])
for i, e in enumerate(exits): e['exit_id'] = '%s%d' % (e['side'], i)
for k, ip in enumerate(C.get('inner_portals', [])):
    exits.append(dict(side=ip['side'], edge_px=ip['at'], portal=ip['at'], landing=ip['landing'], cells=0, edge_gap_cells=99,
                      exit_id='I%d' % k, inner=True, inner_note=ip.get('note', '')))
# links by side: "N", "E", "S", "W"; when a side has 2+ exits use "S-1", "S-2"... ordered left->right / top->bottom
bys = {}
for e in exits: bys.setdefault(e['side'], []).append(e)
links = {}
for side, es in bys.items():
    es = [e for e in es if not e.get('inner')]
    es.sort(key=lambda e: e['edge_px'][0] if side in 'NS' else e['edge_px'][1])
    for k, e in enumerate(es):
        key = side if len(es) == 1 else '%s-%d' % (side, k + 1)
        e['side_key'] = key
        if C.get('links', {}).get(key): links[e['exit_id']] = C['links'][key]
for e in exits:
    if e.get('inner'):
        e['side_key'] = 'inner'; ip = C['inner_portals'][int(e['exit_id'][1:])]; links[e['exit_id']] = ip['to']
print('exits:', [(e['exit_id'], e.get('side_key'), e['edge_px'], e['cells'], e['edge_gap_cells']) for e in exits])
# ---------------------------------------------------------------- objects
FOLDER = {'tree_oak': CORE + '/vegetation/oak', 'tree_pine': CORE + '/vegetation/pine', 'tree_birch': CORE + '/vegetation/birch'}
def folder(a):
    if a in ('tree_cluster', 'tree_pine_bright', 'tree_bush_wide', 'tree_round_small', 'tree_pine_snow'): return TREES_V2 + '/' + a
    return FOLDER.get(a) or CORE + '/rocks/' + a
objs = []
def place(asset, ax, ay, disp, oid):
    p = folder(asset); md = json.load(open('%s/%s/metadata.json' % (REPO, p))); sw, sh = md['sizePx']; k = disp / sw
    o = dict(id=oid, asset=asset, folder=p, md=md, anchor=[round(ax), round(ay)], display=[round(sw * k), round(sh * k)])
    o['x0'], o['y0'] = ax - md['anchorPx'][0] * k, ay - md['anchorPx'][1] * k
    tw = lambda poly: [[round(o['x0'] + u * k, 1), round(o['y0'] + vv * k, 1)] for u, vv in poly]
    o['collision'] = [tw(pp) for pp in md['collision']['polygons']]; o['occlusion'] = [tw(pp) for pp in md.get('occlusion', {}).get('polygons', [])]
    objs.append(o); return o
keep = np.zeros((H, W), bool); yy, xx = np.ogrid[:H, :W]
for e in exits:
    for pt, r in ((e['portal'], 230), (e['landing'], 260)): keep |= (xx - pt[0]) ** 2 + (yy - pt[1]) ** 2 < r ** 2
for x0, y0, x1, y1 in C.get('open_boxes', []): keep[max(0, y0 - 120):y1 + 120, max(0, x0 - 160):x1 + 160] = True
for b in bridges: keep[max(0, int(b['y0']) - 140):int(b['y0'] + b['h']) + 140, max(0, int(b['x0']) - 220):int(b['x0'] + b['w']) + 220] = True
main_px = np.repeat(np.repeat(main_cells, CELL, 0), CELL, 1)[:H, :W]
pathish = path | ndi.binary_dilation(path, iterations=4)
path_d = ndi.distance_transform_edt(~path) if path.any() else np.full((H, W), 1e6); far = ndi.distance_transform_edt(floor)
trees = []
cands = np.argwhere(far[::8, ::8] > C.get('tree_floor_dist', 18)) * 8; rng.shuffle(cands)
TD = 256
for (y, x) in cands:
    if len(trees) >= C.get('n_trees', 50): break
    if y < 200 or y > H - 30 or x < 60 or x > W - 60: continue
    if any((x - a) ** 2 + (y - b) ** 2 < C.get('tree_gap', 240) ** 2 for a, b in trees): continue
    reg = (slice(max(0, int(y - 0.86 * TD)), int(y - 0.3 * TD)), slice(max(0, int(x - 0.42 * TD)), min(W, int(x + 0.42 * TD))))
    if keep[reg].any() or path[reg].mean() > C.get('tree_path_frac', 0.03) or water[reg].mean() > 0.10 or path_d[y, x] < C.get('tree_path_dist', 60) or keep[y, x]: continue
    if C.get('trees_reachable_only') and not main_px[y, x]: continue
    trees.append((x, y))
trees.sort(key=lambda t: t[1])
TS = C['tree_set']; TW = C.get('tree_weights')
for i, (x, y) in enumerate(trees): place(TS[rng.choice(len(TS), p=TW) if TW else rng.integers(len(TS))], x, y, TD, 'tree_%02d' % i)
rock_near = ndi.binary_dilation(cliff | water_b, iterations=C.get('rock_ring', [10, 26])[1]) & ~ndi.binary_dilation(cliff | water_b, iterations=C.get('rock_ring', [10, 26])[0]) & floor & main_px
rc = np.argwhere(rock_near[::10, ::10]) * 10; rng.shuffle(rc); rocks = []
for (y, x) in rc:
    if len(rocks) >= C.get('n_rocks', 10): break
    if any((x - a) ** 2 + (y - b) ** 2 < C.get('rock_gap', 170) ** 2 for a, b in rocks + trees): continue
    if keep[max(0, y - 80):y + 20, max(0, x - 80):x + 80].any() or path_d[y, x] < C.get('rock_path_dist', 50) or path[max(0, y - 70):y + 10, max(0, x - 70):x + 70].mean() > C.get('rock_path_frac', 0.0): continue
    rocks.append((x, y))
for i, (x, y) in enumerate(rocks): place(['rock_01', 'rock_02', 'rock_03'][i % 3], x, y, int(rng.choice([112, 128, 144])), 'rock_%02d' % i)
# ---------------------------------------------------------------- shadows for rocks (trees carry their own shadow.png)
def make_shadow(o):
    sil = Image.open('%s/%s/sprite.png' % (REPO, o['folder'])).convert('RGBA').resize(tuple(o['display']), Image.LANCZOS)
    a = np.array(sil)[..., 3].astype(np.float32) / 255; w, hh = o['display']; by = o['anchor'][1] - o['y0']
    pad = int(0.9 * w); out = np.zeros((hh + pad, w + pad), np.float32)
    ys, xs = np.nonzero(a > 0.3); hgt = np.clip(by - ys, 0, None)
    nx = (xs + 0.55 * hgt).astype(int); ny = (by + 0.16 * hgt).astype(int); ok = (nx < w + pad) & (ny < hh + pad)
    np.maximum.at(out, (ny[ok], nx[ok]), 1.0)
    out = ndi.gaussian_filter(ndi.binary_closing(out > 0, iterations=3).astype(np.float32), 4) * 0.33
    img = np.zeros(out.shape + (4,), np.uint8); img[..., 3] = (out * 255).clip(0, 255).astype(np.uint8)
    name = 'shadows/%s_%d.png' % (o['asset'], w); Image.fromarray(img, 'RGBA').save(OUT + '/' + name)
    return OUTREL + '/' + name, img.shape[1], img.shape[0]
entries = []
for o in objs:
    p = o['folder'] + '/'; ay = o['anchor'][1]
    box = lambda f: dict(file=p + f, x=round(o['x0']), y=round(o['y0']), w=o['display'][0], h=o['display'][1])
    if o['asset'].startswith('tree'):
        parts = [dict(part='shadow', layer='shadow', sortY=None, fade=None, **box('shadow.png')),
                 dict(part='trunk', layer='entity', sortY=ay, fade=None, **box('trunk.png')),
                 dict(part='canopy', layer='fg', sortY=ay, fade=0.35, **box('canopy.png'))]
    else:
        sf, sw_, sh_ = make_shadow(o)
        parts = [dict(part='shadow', layer='shadow', file=sf, x=round(o['x0']), y=round(o['y0']), w=sw_, h=sh_, sortY=None, fade=None),
                 dict(part='sprite', layer='entity', sortY=ay, fade=None, **box('sprite.png'))]
    entries.append(dict(id=o['id'], asset=o['asset'], anchor=o['anchor'], display=o['display'], parts=parts, collision=o['collision'], occlusion=o['occlusion']))
for b in bridges:
    bx, by = round(b['x0']), round(b['y0']); ay = b['anchor'][1]; f = lambda n: BR + '/' + n
    entries.append(dict(id=b['id'], asset='wood_bridge', anchor=b['anchor'], display=[b['w'], b['h']],
        parts=[dict(part='deck', layer='ground', file=f('deck.png'), x=bx, y=by, w=b['w'], h=b['h'], sortY=None, fade=None),
               dict(part='rail_back', layer='entity', file=f('rail_back.png'), x=bx, y=by, w=b['w'], h=b['h'], sortY=round(ay - 34 * b['w'] / 384), fade=None),
               dict(part='rail_front', layer='entity', file=f('rail_front.png'), x=bx, y=by, w=b['w'], h=b['h'], sortY=round(ay + 46 * b['w'] / 384), fade=None)],
        collision=b['rails'], walkable=[b['deck']], occlusion=[],
        note='deck = ground layer (drawn after ground, before shadows), walkable override over water; rails block; rail_back/rail_front Y-sorted separately'))
# ---------------------------------------------------------------- collision
def raster(polys):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for pp in polys: d.polygon([tuple(vv) for vv in pp], fill=255)
    return np.array(m) > 0
foot = raster([pp for o in objs for pp in o['collision']] + [pp for b in bridges for pp in b['rails']])
grid = tgrid | (cov(foot) >= 0.25)
for o in objs: grid[min(GH - 1, int(o['anchor'][1] - 2) // CELL), min(GW - 1, int(o['anchor'][0]) // CELL)] = True
grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = True
lab, n = ndi.label(~grid); sz = ndi.sum(np.ones_like(lab), lab, range(1, n + 1)); main2 = 1 + int(np.argmax(sz))
closed = int(((~grid) & (lab != main2)).sum()); grid |= (lab != main2) & ~grid
lab, n = ndi.label(~grid)
walk = lambda p: bool(not grid[int(p[1]) // CELL, int(p[0]) // CELL])
# ---------------------------------------------------------------- zones
dist = ndi.distance_transform_edt(~grid)
first = next((e for e in exits if links.get(e['exit_id']) == C.get('safe_near')), exits[0] if exits else None)
if first:
    fy, fx = first['landing'][1] // CELL, first['landing'][0] // CELL
    yyc, xxc = np.mgrid[:GH, :GW]
    score = np.where(~grid, np.minimum(dist, 8) - 0.08 * np.hypot(yyc - fy, xxc - fx), -1e9)
    sy_, sx_ = np.unravel_index(np.argmax(score), score.shape)
else:
    sy_, sx_ = np.unravel_index(np.argmax(dist), dist.shape)
safe = dict(x=round((sx_ + 0.5) * CELL), y=round((sy_ + 0.5) * CELL), r=round(min(dist[sy_, sx_], 12) * CELL))
portals = []
for e in exits:
    portals.append(dict(exit_id=e['exit_id'], side=e['side'], side_key=e.get('side_key'), to=links.get(e['exit_id']), active=bool(links.get(e['exit_id'])),
                        x=e['portal'][0], y=e['portal'][1], landing=dict(x=e['landing'][0], y=e['landing'][1]),
                        no_spawn=dict(x=e['landing'][0], y=e['landing'][1], r=120),
                        walkable=walk(e['portal']) and walk(e['landing']), trail_reaches_edge=e['edge_gap_cells'] <= 1, trail_end_gap_cells=e['edge_gap_cells'], inner_alcove=bool(e.get('inner')), note=e.get('inner_note', '')))
wanted = C.get('wanted_links', [])
missing = [d for d in wanted if d not in links.values()]
zones = dict(safe=safe, portals=portals, unassigned_links=missing,
             note='portal = trigger point near the path end; landing = where a player arriving from that map appears; no_spawn r 120 around landing')
def rle(gg):
    rows = []
    for r in range(gg.shape[0]):
        c = np.nonzero(gg[r])[0]; out = []; i = 0
        while i < len(c):
            j = i
            while j + 1 < len(c) and c[j + 1] == c[j] + 1: j += 1
            out.append(str(c[i]) if i == j else '%d-%d' % (c[i], c[j])); i = j + 1
        rows.append(','.join(out))
    return rows
json.dump(dict(map=mid, world=[W, H], cell_px=CELL, grid=[GW, GH], blocked_pct=round(100 * float(grid.mean()), 1), walkable_regions=int(n),
               grid_rle=rle(grid)), open(OUT + '/collision.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(dict(map=mid, name=C['name'], world=[W, H], ground=OUTREL + '/ground_%dx%d.webp' % (W, H), source_frame=C['frame_rel'],
               asset_library=[CORE, TREES_V2],
               draw_order='ground -> all shadow parts -> Y-sort(entity parts + characters by sortY / feet y); fg part drawn right after its own entity part (same sortY)',
               fade_rule='fg part fades to its fade value when a character with feet y < object anchor y is inside the object occlusion polygon',
               zones=zones, objects=entries), open(OUT + '/objects.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
stats = dict(bridges=[dict(id=b['id'], anchor=b['anchor'], display=[b['w'], b['h']], deck_walkable=all(walk(p) for p in [[ (b['deck'][0][0]+b['deck'][1][0])/2, (b['deck'][0][1]+b['deck'][2][1])/2 ]])) for b in bridges], map=mid, world=[W, H], grid=[GW, GH], trees=len(trees), rocks=len(rocks), blocked_pct=round(100 * float(grid.mean()), 1), regions=int(n),
             closed_unreachable_cells=closed, safe=safe, safe_walkable=walk([safe['x'], safe['y']]), portals=portals, missing_links=missing,
             tree_mix={a: sum(1 for o in objs if o['asset'] == a) for a in sorted(set(o['asset'] for o in objs))})
json.dump(stats, open(OUT + '/tools/build_stats.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in stats.items() if k != 'portals'}, ensure_ascii=False))
for p in portals: print('  portal', p['exit_id'], p['side'], '->', p['to'], (p['x'], p['y']), 'landing', (p['landing']['x'], p['landing']['y']), 'ok' if p['walkable'] else 'NOT WALKABLE')
