"""Side-view cave package (hang4/5/6 share one layout). python build_side.py <hang4|hang5|hang6>
Outputs art-tests/maps/<id>-v1/: ground webp (backdrop = the painting), sideview.json (platform polylines, ladders, doors/portals,
spawn slots, chests), collision.json (strip grid for the current top-down engine: only a thin band on each floor + ladder
columns are walkable), preview.jpg, collision_debug.jpg, REPORT.md."""
import json, sys, os, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'; HERE = os.path.dirname(os.path.abspath(__file__))
mid = sys.argv[1]
INFO = {'hang4': dict(name='Hang Pha Lê Sâu', theme='pha lê tím/xanh', D1='hangphale', D2=None),
        'hang5': dict(name='Hang Băng Sâu', theme='băng', D1='hangbang', D2='boss_bang'),
        'hang6': dict(name='Hang Lửa Sâu', theme='dung nham', D1='hanglua', D2='bosslua')}[mid]
OUTREL = 'art-tests/maps/%s-v1' % mid; OUT = REPO + '/' + OUTREL; os.makedirs(OUT + '/tools', exist_ok=True)
L = json.load(open(HERE + '/layout_hang4.json', encoding='utf-8'))
FW, FH = 1536, 1024; CELL = 28; GW, GH = 138, 92; W, H = GW * CELL, GH * CELL; k = W / FW
P = lambda x, y: [round(x * k), round(y * k)]
Image.open(HERE + '/%s_up4.png' % mid).convert('RGB').resize((W, H), Image.LANCZOS).save(OUT + '/ground_%dx%d.webp' % (W, H), 'WEBP', quality=92, method=6)
plats = [dict(id=p['id'], kind=p['kind'], pts=[P(x, y) for x, y in p['pts']]) for p in L['platforms']]
ladders = [dict(id=l['id'], x=round(l['x'] * k), top=round(l['top'] * k), bottom=round(l['bottom'] * k), w=70) for l in L['ladders']]
def floor_y(pl, x):
    xs = [q[0] for q in pl['pts']]; ys = [q[1] for q in pl['pts']]
    return float(np.interp(x, xs, ys)) if xs[0] <= x <= xs[-1] else None
# ---- strip grid: cell walkable if its centre is within [floor-56, floor+8] of some platform at that x, or in a ladder column
grid = np.ones((GH, GW), bool)
for pl in plats:                                   # sample along the polyline (arc length) so steep steps stay connected
    for (xa, ya), (xb, yb) in zip(pl['pts'][:-1], pl['pts'][1:]):
        n_ = int(np.hypot(xb - xa, yb - ya) // 6) + 1
        for t in np.linspace(0, 1, n_ + 1):
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            c = int(x // CELL); r0, r1 = int((y - 50) // CELL), int((y + 4) // CELL)
            if 0 <= c < GW: grid[max(0, r0):min(GH, r1 + 1), c] = False
for l in ladders:
    c0, c1 = int((l['x'] - l['w'] / 2) // CELL), int((l['x'] + l['w'] / 2) // CELL)
    grid[int((l['top'] - 56) // CELL):int(l['bottom'] // CELL) + 1, c0:c1 + 1] = False
grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = True
lab, n = ndi.label(~grid)
# ---- doors / portals
links = {'D1': INFO['D1'], 'D2': INFO['D2']}
portals = []
for d in L['doors']:
    x, y = P(d['x'], d['y']); lx = x + (260 if d['x'] < FW / 2 else -260)
    portals.append(dict(id=d['id'], to=links[d['id']], active=bool(links[d['id']]), proposed=True, x=x, y=y - 10,
                        door_box=[round((d['x'] - d['w'] / 2) * k), round((d['y'] - d['h']) * k), round(d['w'] * k), round(d['h'] * k)],
                        landing=dict(x=lx, y=y - 10), no_spawn=dict(x=lx, y=y - 10, r=120)))
# ---- spawn slots along ledges (not bridges), away from doors / ladders
slots = []
for pl in plats:
    if pl['kind'] != 'ledge': continue
    x0, x1 = pl['pts'][0][0] + 90, pl['pts'][-1][0] - 90
    for x in np.arange(x0, x1, 360):
        y = floor_y(pl, x)
        if any(abs(x - p['x']) < 420 and abs(y - p['y']) < 120 for p in portals): continue
        if any(abs(x - l['x']) < 140 and l['top'] - 30 <= y <= l['bottom'] + 30 for l in ladders): continue
        slots.append(dict(x=round(float(x)), y=round(y - 4), platform=pl['id']))
# ---- chests (dig_chest, hidden by default) on quiet ledge ends
CH = 'art-tests/map-asset-core-v1/decorations/dig_chest'; chmd = json.load(open('%s/%s/metadata.json' % (REPO, CH), encoding='utf-8'))
spots = [('P3', 235), ('P0', 1120), ('P4', 1440)]
chests = []
for i, (pid, fx) in enumerate(spots):
    pl = next(p for p in plats if p['id'] == pid); x = round(fx * k); y = round(floor_y(pl, x))
    s = 128 / 256; x0, y0 = round(x - 128 * s), round(y - 216 * s)
    part = lambda q, layer: dict(part=q, layer=layer, file='%s/%s.png' % (CH, q), x=x0, y=y0, w=128, h=128)
    chests.append(dict(id='chest_%02d' % i, anchor=[x, y], platform=pid, default_state='hidden', states=chmd['states'],
                       parts={q: part(q, 'decoration' if q == 'dig_decal' else 'entity') for q in ('dig_decal', 'body', 'lid_closed', 'lid_open')},
                       interaction=dict(type='dig-then-open', radius=48, loot=None)))
start = portals[0]['landing']
safe = dict(x=start['x'], y=start['y'], r=200)
walk = lambda x, y: not grid[int(y) // CELL, int(x) // CELL]
checks = dict(regions=int(n), portals_walkable=[walk(p['x'], p['y']) and walk(p['landing']['x'], p['landing']['y']) for p in portals],
              slots_walkable=all(walk(s_['x'], s_['y'] - 10) for s_ in slots), chests_walkable=[walk(c['anchor'][0], c['anchor'][1] - 10) for c in chests])
SV = dict(map=mid, name=INFO['name'], view='side', world=[W, H], scale_from_frame=round(k, 4), ground=OUTREL + '/ground_%dx%d.webp' % (W, H),
          source='Desktop/map/%s.png (1536x1024, Upscayl ultramix x4)' % mid,
          movement='walk left/right along platform polylines (feet y = floor y at x); climb only on ladders; bridges are platforms',
          platforms=plats, ladders=ladders, portals=portals, safe=safe, spawn_slots=slots, chests=chests,
          hazards=('lava below the bottom floor and lava falls are decoration (no floor there); falling is impossible in strip mode' if mid == 'hang6' else None))
json.dump(SV, open(OUT + '/sideview.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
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
json.dump(dict(map=mid, view='side', mode='strip', world=[W, H], cell_px=CELL, grid=[GW, GH], blocked_pct=round(100 * float(grid.mean()), 1),
               walkable_regions=int(n), note='walkable = thin band standing on each floor + ladder columns; for the current top-down engine',
               grid_rle=rle(grid)), open(OUT + '/collision.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# ---- previews
bg = Image.open(OUT + '/ground_%dx%d.webp' % (W, H)).convert('RGBA')
hero = Image.open(REPO + '/art-tests/hero-edge-clean/cleaned_png/hero-swordsman-male.png').convert('RGBA'); hero = hero.crop(hero.getbbox())
HH = 135; hero = hero.resize((round(hero.width * HH / hero.height), HH), Image.LANCZOS)
comp = bg.copy()
for c in chests:
    for q in chmd['states']['closed']:
        p = c['parts'][q]; comp.alpha_composite(Image.open('%s/%s' % (REPO, p['file'])).convert('RGBA').resize((128, 128), Image.LANCZOS), (p['x'], p['y']))
for (pid, fx) in (('P2', 300), ('P3c', 1150), ('B4', 900)):
    pl = next(p for p in plats if p['id'] == pid); x = round(fx * k); y = floor_y(pl, x)
    comp.alpha_composite(hero, (int(x - hero.width / 2), int(y - HH + 6)))
dbg = comp.copy(); ov = Image.new('RGBA', dbg.size); d = ImageDraw.Draw(ov)
for r in range(GH):
    for c in range(GW):
        if not grid[r, c]: d.rectangle([c * CELL, r * CELL, c * CELL + CELL - 1, r * CELL + CELL - 1], fill=(0, 255, 120, 70))
for pl in plats: d.line([tuple(q) for q in pl['pts']], fill=(255, 230, 0, 255) if pl['kind'] == 'ledge' else (0, 255, 255, 255), width=8)
for l in ladders: d.rectangle([l['x'] - 35, l['top'], l['x'] + 35, l['bottom']], outline=(0, 160, 255, 255), width=8)
for p in portals:
    bx, by, bw, bh = p['door_box']; d.rectangle([bx, by, bx + bw, by + bh], outline=(255, 60, 255, 255), width=10)
    n_ = p['no_spawn']; d.ellipse([n_['x'] - 120, n_['y'] - 120, n_['x'] + 120, n_['y'] + 120], outline=(255, 140, 0, 255), width=6)
for s_ in slots: d.ellipse([s_['x'] - 16, s_['y'] - 32, s_['x'] + 16, s_['y']], fill=(255, 40, 40, 230))
for c in chests: d.ellipse([c['anchor'][0] - 60, c['anchor'][1] - 90, c['anchor'][0] + 60, c['anchor'][1] + 20], outline=(255, 215, 0, 255), width=8)
dbg.alpha_composite(ov); dbg = dbg.convert('RGB').resize((1400, 933), Image.LANCZOS); dd = ImageDraw.Draw(dbg)
for p in portals:
    x, y = p['x'] * 1400 / W, p['y'] * 933 / H; t = '%s -> %s' % (p['id'], p['to'] or 'du tru'); dd.rectangle([x - 50, y + 6, x - 50 + 8 * len(t), y + 20], fill=(0, 0, 0)); dd.text((x - 48, y + 7), t, fill=(255, 255, 255))
dbg.save(OUT + '/collision_debug.jpg', quality=88)
comp.convert('RGB').resize((1400, 933), Image.LANCZOS).save(OUT + '/preview.jpg', quality=90)
x = round(300 * k); y = floor_y(next(p for p in plats if p['id'] == 'P2'), x)
comp.convert('RGB').crop((x - 500, int(y) - 420, x + 500, int(y) + 160)).save(OUT + '/hero_scale.jpg', quality=90)
# ---- report
side_note = {'hang4': '', 'hang5': '', 'hang6': '- Dung nham dưới đáy và các thác dung nham là trang trí, không có sàn ở đó. Ở chế độ dải, nhân vật không thể rơi xuống.\n- Thang L2 (giữa trái, xuống tầng đáy) có vẽ trong tranh nhưng tối màu, nằm sát thác dung nham.\n'}[mid]
R = f"""# {INFO['name']} (`{mid}`): hang đi ngang (side-view) — {mid}-v1

GAME-ART-CORE (Claude), 2026-11-29. Anh Do giữ hang 4-5-6 cũ, chơi **đi ngang**. Không vẽ lại, không sửa code game. **Chờ Luna QC.**
- Nguồn: `Desktop/map/{mid}.png` (1536×1024), chủ đề {INFO['theme']}. Phóng Upscayl ultramix ×4 rồi thu về **{W}×{H}** (×{k:.3f}, lưới {GW}×{GH} ô 28 px).
- Hang 4, 5, 6 **cùng một bố cục** (chỉ khác chủ đề), nên dùng chung một bộ đánh dấu (`tools/layout_hang4.json`, tọa độ khung). Đã chồng lên cả ba tranh để kiểm: khớp.

## Bố cục
- **5 tầng**: tầng đỉnh phải (P0), tầng 1 (P1, P1b), tầng 2 (P2, P2b), tầng 3 (P3, P3b, P3c), tầng đáy (P4).
- **4 cầu dây** (B1–B4) là sàn đi được.
- **4 thang**: L1 (tầng 1 ↔ 2, giữa trái), L2 (tầng 3 ↔ đáy, giữa trái), L3 (đỉnh ↔ tầng 1, phải), L4 (tầng 2 ↔ 3, giữa phải).
- **2 cửa hầm mỏ**: D1 (tầng 1, trái trên), D2 (tầng 3, phải).
- Mọi tầng nối với nhau: **{n} vùng đi được**.
{side_note}
## `sideview.json` (dữ liệu đi ngang)
- `platforms`: đường mặt sàn (polyline, tọa độ thế giới); chân nhân vật đặt ở y của đường tại x đó. `kind`: `ledge` hoặc `bridge`.
- `ladders`: `x`, `top`, `bottom`, `w` 70. Chỉ leo lên xuống ở đây.
- `portals`: cửa hầm, có `door_box`, điểm kích hoạt, `landing`, `no_spawn` r 120.
- `spawn_slots`: **{len(slots)} chỗ sinh quái** trên mặt sàn (không trên cầu), cách cửa ≥ 420 px, cách thang ≥ 140 px.
- `chests`: **3 rương đào** (`dig_chest`, mặc định ẩn), ở đầu tầng yên tĩnh: P3 trái, P0, P4 phải.
- `safe`: ngay điểm hạ cánh của D1, r 200.

## `collision.json` (dùng ngay với engine hiện tại)
- Engine đang là góc nhìn từ trên xuống, nên em xuất thêm **lưới dạng dải**: chỉ một dải cao 2 ô đứng trên mỗi mặt sàn và cột thang là đi được, còn lại chặn.
- Nhân vật đi trái phải dọc tầng, lên xuống bằng thang, giống đi ngang mà không cần trọng lực.
- {round(100 * float(grid.mean()), 1)} % ô chặn, {n} vùng đi được.
- Nếu Luna làm kiểu đi cảnh có trọng lực thì dùng `sideview.json`, bỏ lưới này.

## Cổng (ĐỀ XUẤT, Luna chốt)
Anh Do bỏ map săn quái cũ nên các cổng đang trỏ sang map cũ cần nối lại. Em đề xuất:

| Cửa | Sang | Ghi chú |
|---|---|---|
| D1 | **{INFO['D1']}** | nối ngược từ hang nhìn từ trên xuống cùng chủ đề |
| D2 | **{INFO['D2'] or 'dự trữ'}** | {'đấu trường boss cùng chủ đề' if INFO['D2'] else 'chưa có map đi tiếp'} |

## File
`ground_{W}x{H}.webp`, `sideview.json`, `collision.json`, `preview.jpg` (rương vẽ trạng thái đóng + hero đứng 3 chỗ để xem tỉ lệ), `hero_scale.jpg`, `collision_debug.jpg` (xanh lá = ô đi được, vàng = sàn, xanh lơ = cầu, xanh dương = thang, tím = cửa, đỏ = chỗ sinh quái, vàng tròn = rương), `tools/`.
"""
open(OUT + '/REPORT.md', 'w', encoding='utf-8').write(R)
for f in ('build_side.py', 'layout_hang4.json', 'overlay.py'):
    open(OUT + '/tools/' + f, 'w', encoding='utf-8').write(open(HERE + '/' + f, encoding='utf-8').read())
print(mid, checks, 'slots', len(slots), 'blocked', round(100 * float(grid.mean()), 1))
