"""Place dig chests (map-asset-core-v1/decorations/dig_chest) in a built map: tucked-away walkable spots
(pockets, dead ends, behind trees), far from portals/landings/safe and from each other. Writes objects.json -> "chests"
+ zones.chests, chests.jpg. Collision of a chest is state-dependent (closed/open only), so it is NOT baked into collision.json."""
import json, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'; CH = 'art-tests/map-asset-core-v1/decorations/dig_chest'
mid = sys.argv[1]; N = int(sys.argv[2]); OUT = REPO + '/art-tests/maps/%s-v1' % mid
M = json.load(open(OUT + '/objects.json', encoding='utf-8')); C = json.load(open(OUT + '/collision.json', encoding='utf-8'))
CELL = C['cell_px']; GW, GH = C['grid']; W, H = M['world']
grid = np.zeros((GH, GW), bool)
for r, row in enumerate(C['grid_rle']):
    for p in (row.split(',') if row else []):
        a, _, b = p.partition('-'); grid[r, int(a):int(b or a) + 1] = True
md = json.load(open('%s/%s/metadata.json' % (REPO, CH), encoding='utf-8'))
free = ~grid
clear = ndi.distance_transform_edt(free)                       # cells to nearest blocked
pocket = ndi.uniform_filter(grid.astype(float), 11)             # share of blocked cells around (enclosed = secret)
z = M['zones']; avoid = []
for p in z['portals']: avoid += [(p['x'], p['y'], 520), (p['landing']['x'], p['landing']['y'], 520)]
avoid.append((z['safe']['x'], z['safe']['y'], z['safe']['r'] + 350))
yy, xx = np.mgrid[:GH, :GW]; cx, cy = (xx + 0.5) * CELL, (yy + 0.5) * CELL
ok = free & (clear >= 2.5) & (clear <= 6) & (xx > 3) & (yy > 3) & (xx < GW - 4) & (yy < GH - 4)
for ax, ay, r in avoid: ok &= (cx - ax) ** 2 + (cy - ay) ** 2 > r ** 2
for o in M['objects']:                                          # not on top of a tree / rock base
    ax, ay = o['anchor']; ok &= (cx - ax) ** 2 + (cy - ay) ** 2 > 110 ** 2
dp = np.full((GH, GW), 1e9)
for ax, ay, _ in avoid: dp = np.minimum(dp, np.hypot(cx - ax, cy - ay))
rng = np.random.default_rng(3)
score = pocket * 2.0 + np.clip(dp / 1500, 0, 1) + rng.random((GH, GW)) * 0.15
picks = []
for _ in range(N):
    s = np.where(ok, score, -1e9)
    for px, py in picks: s[(cx - px) ** 2 + (cy - py) ** 2 < 900 ** 2] = -1e9
    i = np.unravel_index(np.argmax(s), s.shape)
    if s[i] < -1e8: break
    picks.append((round(float(cx[i])), round(float(cy[i]))))
k = 128 / md['sizePx'][0]
chests = []
for n, (x, y) in enumerate(picks):
    x0, y0 = round(x - md['anchorPx'][0] * k), round(y - md['anchorPx'][1] * k)
    tw = lambda poly: [[round(x0 + u * k, 1), round(y0 + v * k, 1)] for u, v in poly]
    part = lambda pid, layer: dict(part=pid, layer=layer, file='%s/%s.png' % (CH, pid), x=x0, y=y0, w=128, h=128, sortY=y if layer == 'entity' else None)
    chests.append(dict(id='chest_%02d' % n, asset='dig_chest', anchor=[x, y], display=[128, 128], default_state='hidden',
                       states={s: [p for p in md['states'][s]] for s in md['states']},
                       parts={'dig_decal': part('dig_decal', 'decoration'), 'body': part('body', 'entity'),
                              'lid_closed': part('lid_closed', 'entity'), 'lid_open': part('lid_open', 'entity')},
                       draw_order_in_state='dig_decal -> body -> lid_closed (closed/buried) | dig_decal -> lid_open -> body (open)',
                       collision=tw(md['collision']['polygons'][0]), collision_states=md['collision']['enabledStates'],
                       interaction=dict(type='dig-then-open', radius=48, loot=None, note='Luna: thời gian đào, phần thưởng, lưu trạng thái'),
                       walkable_spot=True, clearance_cells=float(round(clear[y // CELL, x // CELL], 1))))
M['chests'] = chests
z['chests'] = [dict(id=c['id'], x=c['anchor'][0], y=c['anchor'][1], r=48) for c in chests]
json.dump(M, open(OUT + '/objects.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# preview: composite + chests drawn closed + markers
img = Image.open(OUT + '/composite_%dx%d.jpg' % (W, H)).convert('RGBA')
for c in chests:
    for pid in c['states']['closed']:
        p = c['parts'][pid]; img.alpha_composite(Image.open('%s/%s' % (REPO, p['file'])).convert('RGBA').resize((128, 128), Image.LANCZOS), (p['x'], p['y']))
SW = 1400; SH = round(SW * H / W); sm = img.convert('RGB').resize((SW, SH), Image.LANCZOS); d = ImageDraw.Draw(sm)
for c in chests:
    x, y = c['anchor'][0] * SW / W, c['anchor'][1] * SH / H
    d.ellipse([x - 22, y - 26, x + 22, y + 18], outline=(255, 215, 0), width=3); d.text((x + 24, y - 8), c['id'], fill=(255, 255, 255))
for p in z['portals']:
    x, y = p['x'] * SW / W, p['y'] * SH / H; d.ellipse([x - 10, y - 10, x + 10, y + 10], outline=(0, 220, 255), width=3)
s = z['safe']; x, y, r = s['x'] * SW / W, s['y'] * SH / H, s['r'] * SW / W; d.ellipse([x - r, y - r, x + r, y + r], outline=(60, 255, 60), width=3)
sm.save(OUT + '/chests.jpg', quality=88)
print(mid, len(chests), [(c['id'], c['anchor'], c['clearance_cells']) for c in chests])
