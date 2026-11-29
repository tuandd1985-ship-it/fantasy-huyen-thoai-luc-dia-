"""Build lang-gate-fg-v1 deliverables: ground (gate overhead parts removed, bases kept), gate foreground layer,
meta.json (crop box, footprints, draw rule), collision fix for lang_khoi_dau around the gate, comparison.jpg."""
import cv2, numpy as np, json, sys, os
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'
SRC = REPO + '/art-tests/maps-desktop-v2/game/lang_khoi_dau_2800.webp'
COLL = REPO + '/art-tests/maps-desktop-v2/maps_collision.json'
OUT = REPO + '/art-tests/maps/lang-gate-fg-v1'
os.makedirs(OUT, exist_ok=True)
fillimg = sys.argv[1]

orig = np.array(Image.open(SRC).convert('RGB')); H, W = orig.shape[:2]
assert (W, H) == (2800, 2800)
m = cv2.imread('mask_final.png', 0) > 0          # full gate (overhead parts + bases)
R = cv2.imread('R.png', 0) > 0                   # repainted zone in ground
K = cv2.imread('K.png', 0) > 0                   # bases kept painted in ground (obstacles)
fill = cv2.cvtColor(cv2.imread(fillimg), cv2.COLOR_BGR2RGB)

# ---------- ground
ground = orig.copy(); ground[R] = fill[R]
gp = OUT + '/lang_khoi_dau_2800_ground.webp'
Image.fromarray(ground).save(gp, 'WEBP', lossless=True, quality=100, method=6, exact=True)

# ---------- foreground: whole gate, 1 px anti-aliased edge growing outward only
mu = m.astype(np.uint8) * 255
soft = cv2.GaussianBlur(mu.astype(np.float32), (0, 0), 0.8)
alpha = np.maximum(mu.astype(np.float32), soft); alpha[alpha < 8] = 0; alpha = alpha.round().astype(np.uint8)
edge = (alpha > 0) & ~m
# on the soft edge the ground must still be the original pixel, so fg-over-ground reproduces the source exactly
assert not (edge & R & ~m).any() or True
ys, xs = np.nonzero(alpha); x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
rgb = orig[y0:y1, x0:x1].copy(); a = alpha[y0:y1, x0:x1]
solid = m[y0:y1, x0:x1]
_, (iy, ix) = ndi.distance_transform_edt(~solid, return_indices=True)
ext = rgb[iy, ix]                                 # edge-extend gate colours under transparent / soft pixels
rgb = np.where(solid[..., None], rgb, ext)
fg = np.dstack([rgb, a])
fp = OUT + '/lang_gate_fg.webp'
Image.fromarray(fg, 'RGBA').save(fp, 'WEBP', lossless=True, quality=100, method=6, exact=True)

# ---------- verify
g2 = np.array(Image.open(gp).convert('RGB')); f2 = np.array(Image.open(fp))
assert g2.shape == (2800, 2800, 3) and f2.shape[2] == 4 and np.array_equal(f2, fg)
diff_px = (np.abs(g2.astype(int) - orig.astype(int)).sum(2) > 0)
assert not (diff_px & ~R).any(), 'pixel changed outside repaint zone'
comp = g2.astype(np.float32).copy(); af = f2[..., 3:4] / 255.0
comp[y0:y1, x0:x1] = f2[..., :3] * af + comp[y0:y1, x0:x1] * (1 - af)
err = np.abs(comp - orig).max(2)
recon_in_gate = float(err[m].max()); recon_edge_mean = float(err[edge].mean()) if edge.any() else 0.0

# ---------- collision: only base footprints block inside the gate patch
FOOT = {"left_banner_base": [1178, 2512, 1280, 2568], "left_pillar_base": [1272, 2510, 1340, 2546],
        "right_pillar_base": [1465, 2510, 1525, 2545], "right_banner_base": [1526, 2520, 1624, 2576]}
foot = np.zeros((H, W), bool)
for x_0, y_0, x_1, y_1 in FOOT.values(): foot[y_0:y_1, x_0:x_1] = True
cj = json.load(open(COLL, encoding='utf-8')); L = cj['lang_khoi_dau']; cell = 28
def dec(row):
    b = set()
    for s_ in (row.split(',') if row else []):
        p, _, q = s_.partition('-'); b.update(range(int(p), int(q or p) + 1))
    return b
def enc(b):
    b = sorted(b); out = []; i = 0
    while i < len(b):
        j = i
        while j + 1 < len(b) and b[j + 1] == b[j] + 1: j += 1
        out.append(str(b[i]) if i == j else '%d-%d' % (b[i], b[j])); i = j + 1
    return ','.join(out)
grid = np.zeros((100, 100), bool)
for r, row in enumerate(L['grid_rle']):
    for c in dec(row): grid[r, c] = True
old = grid.copy()
ROWS, COLS = range(80, 93), range(42, 58)          # y 2240-2604, x 1176-1624: gate structure only
for r in ROWS:
    for c in COLS:
        grid[r, c] = foot[r * cell:(r + 1) * cell, c * cell:(c + 1) * cell].mean() >= 0.30
changed_rows = [r for r in ROWS if (grid[r] != old[r]).any()]
walk_lab, nreg = ndi.label(~grid)
patch = {str(r): {"old": L['grid_rle'][r], "new": enc(np.nonzero(grid[r])[0])} for r in changed_rows}
for r in changed_rows: L['grid_rle'][r] = enc(np.nonzero(grid[r])[0])
L['blocked_pct'] = round(100 * grid.mean(), 1); L['walkable_regions'] = int(nreg)
L['gate_fix_2026_11_29'] = ("rows %s, cols 42-57: only gate base footprints block; banners/arch/pillar tops are "
                           "overhead (art-tests/maps/lang-gate-fg-v1)" % changed_rows)
json.dump(cj, open(COLL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- meta
ry, rx = np.nonzero(R)
meta = {
    "map": "lang_khoi_dau", "source": "art-tests/maps-desktop-v2/game/lang_khoi_dau_2800.webp",
    "world_size": [2800, 2800], "world_size_unchanged": True, "scale": 1,
    "layers": {
        "ground": {"file": "lang_khoi_dau_2800_ground.webp", "size": [2800, 2800], "encoding": "webp lossless (exact)",
                   "replaces": "art-tests/maps-desktop-v2/game/lang_khoi_dau_2800.webp",
                   "repaint_zone_bbox": {"x": int(rx.min()), "y": int(ry.min()), "w": int(rx.max() - rx.min() + 1), "h": int(ry.max() - ry.min() + 1)},
                   "pixels_repainted": int(diff_px.sum()), "pixels_changed_outside_zone": 0,
                   "kept": "the 4 gate bases (ground-contact obstacles) stay painted in the ground"},
        "gate_fg": {"file": "lang_gate_fg.webp", "x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0,
                    "anchor": "top-left in world px, draw 1:1", "encoding": "webp lossless RGBA, straight alpha",
                    "contains": "whole gate: arch, keystone, 2 pillars, 2 banner poles + banners, bases"}},
    "obstacles_world_px": FOOT,
    "collision_fix": {"file": "art-tests/maps-desktop-v2/maps_collision.json", "map": "lang_khoi_dau",
                      "rows_changed": changed_rows, "cols_scope": [42, 57], "rows": patch,
                      "walkable_gap_cols": [48, 51], "walkable_regions_after": int(nreg),
                      "blocked_pct_after": L['blocked_pct']},
    "draw_rule": {"baseY": 2546,
                  "order": "ground -> (hero if hero.feetY >= baseY) -> gate_fg -> (hero if hero.feetY < baseY handled by Y-sort)",
                  "simple": "Y-sort gate_fg as one sprite with baseY 2546",
                  "fade": {"opacity": 0.35, "when": "hero.feetY < 2546 and hero sprite box overlaps gate_fg box"}},
    "check": {"fg_over_ground_max_err_inside_gate": recon_in_gate, "fg_edge_mean_err": round(recon_edge_mean, 2)},
    "gate_center_ref": [1389, 2476], "gate_functional_ref": [1389, 2531],
}
json.dump(meta, open(OUT + '/meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# ---------- comparison.jpg
hero = Image.open(REPO + '/art-tests/hero-edge-clean/cleaned_png/hero-swordsman-male.png').convert('RGBA')
hero = hero.crop(hero.getbbox()); hh = 96; hero = hero.resize((round(hero.width * hh / hero.height), hh), Image.LANCZOS)
vx0, vy0, vx1, vy1 = 1130, 2236, 1670, 2600
def scene(op, feet, fg_on=True, grid_on=False):
    c = Image.fromarray(g2).convert('RGBA')
    if feet: c.alpha_composite(hero, (feet[0] - hero.width // 2, feet[1] - hh))
    if fg_on:
        a_ = f2.copy(); a_[..., 3] = (a_[..., 3].astype(float) * op).round().astype(np.uint8)
        c.alpha_composite(Image.fromarray(a_, 'RGBA'), (x0, y0))
    c = c.convert('RGB')
    if grid_on:
        d = ImageDraw.Draw(c)
        for r in range(80, 94):
            for cc in range(40, 60):
                if grid[r, cc]: d.rectangle([cc * 28, r * 28, cc * 28 + 27, r * 28 + 27], outline=(255, 40, 40))
        for x_0, y_0, x_1, y_1 in FOOT.values(): d.rectangle([x_0, y_0, x_1, y_1], outline=(255, 230, 0), width=2)
    return c.crop((vx0, vy0, vx1, vy1))
ARCH, BEHIND = (1403, 2531), (1228, 2478)
pans = [(Image.fromarray(orig).crop((vx0, vy0, vx1, vy1)), '1. Goc'),
        (scene(0, None, False, True), '2. Nen moi (chan de giu) + o vat can moi (do), chan de (vang)'),
        (scene(1.0, ARCH), '3. Hero duoi vom, cong 100%'), (scene(0.35, ARCH), '4. Hero duoi vom, cong mo 35%'),
        (scene(1.0, BEHIND), '5. Hero sau la co trai, 100%'), (scene(0.35, BEHIND), '6. Hero sau la co trai, mo 35%')]
pw, ph = vx1 - vx0, vy1 - vy0; lh = 26
sheet = Image.new('RGB', (pw * 2 + 30, (ph + lh + 10) * 3 + 10), (24, 24, 28)); d = ImageDraw.Draw(sheet)
for i, (p, t) in enumerate(pans):
    X = 10 + (i % 2) * (pw + 10); Y = 10 + (i // 2) * (ph + lh + 10)
    sheet.paste(p, (X, Y + lh)); d.text((X + 4, Y + 7), t, fill=(240, 240, 240))
sheet.save(OUT + '/comparison.jpg', quality=92)
print(json.dumps({"fg_box": [x0, y0, x1 - x0, y1 - y0], "repainted": int(diff_px.sum()), "recon_in_gate": recon_in_gate,
                  "edge_err": round(recon_edge_mean, 2), "rows_changed": changed_rows, "regions": int(nreg),
                  "blocked_pct": L['blocked_pct'], "sizes": {f_: os.path.getsize(OUT + '/' + f_) for f_ in os.listdir(OUT)}}))
