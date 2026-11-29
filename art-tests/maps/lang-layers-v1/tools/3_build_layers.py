"""Build lang-layers-v1: ground with overhead parts removed (texture-quilted fill), one sprite per object with baseY,
collision grid where only footprints / terrain / water block. Gate zone keeps the gate-fg-v1 result."""
import cv2, numpy as np, json, os, sys
from scipy import ndimage as ndi
from PIL import Image
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'
OUT = REPO + '/art-tests/maps/lang-layers-v1'; os.makedirs(OUT + '/objects', exist_ok=True)
orig = np.array(Image.open(REPO + '/art-tests/maps-desktop-v2/game/lang_khoi_dau_2800.webp').convert('RGB')); H, W = orig.shape[:2]
gate_ground = np.array(Image.open(REPO + '/art-tests/maps/lang-gate-fg-v1/lang_khoi_dau_2800_ground.webp').convert('RGB'))
GB = (1160, 2262, 1642, 2592)                       # gate zone (x0,y0,x1,y1) incl. margin: handled by gate-fg-v1
gate = np.zeros((H, W), bool); gate[GB[1]:GB[3], GB[0]:GB[2]] = True
lab1 = np.load('obj_lab.npy'); F = np.load('F4.npy'); T = np.load('T4.npy'); leaf = np.load('leaf4.npy'); water = np.load('water.npy')
hsv = cv2.cvtColor(orig, cv2.COLOR_RGB2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
obj = lab1 > 0
F &= ~gate
# ---------------- instances (overhead parts)
pieces = np.where(obj & ~T & ~gate, lab1, 0)
OVm = (pieces > 0) & ~F
# grow every piece 2 px into open ground so anti-aliased outlines travel with the sprite
grow = ndi.binary_dilation(pieces > 0, iterations=2) & ~obj & ~water & ~gate
_, (iy, ix) = ndi.distance_transform_edt(pieces == 0, return_indices=True)
own = pieces.copy(); own[grow] = pieces[iy, ix][grow]
R = (OVm | grow) & ~F                                  # ground pixels to repaint
# drop sprites whose overhead part is tiny (fully footprint objects need no sprite: they stay painted on ground)
ids, cnt = np.unique(own[OVm], return_counts=True)
keep = set(ids[cnt >= 250].tolist())
drop = np.isin(own, [i for i in np.unique(own) if i and i not in keep])
R &= ~drop
print('sprites', len(keep), 'repaint px', int(R.sum()))
# ---------------- ground fill (quilted texture from clean ground of this map)
grass = (h >= 28) & (h <= 52) & (s > 60) & (v > 120)
path = (h >= 8) & (h <= 27) & (s > 30) & (v > 160)
gl, n = ndi.label(ndi.binary_opening((s < 50) & (v > 140), iterations=2)); sz = ndi.sum(np.ones_like(gl), gl, range(1, n + 1))
plaza = np.isin(gl, 1 + np.nonzero(sz > 20000)[0])
known = ~obj & ~water & ~R & (grass | path | plaza)
dn, (ny, nx) = ndi.distance_transform_edt(~known, return_indices=True)
cls = np.select([path[ny, nx] & ~plaza[ny, nx], plaza[ny, nx]], [1, 2], 0)
avoid = ndi.binary_dilation(obj | water, iterations=6)
win = 96; pools = {0: [], 1: [], 2: []}
for y in range(0, H - win, 16):
    for x in range(0, W - win, 16):
        if avoid[y:y + win, x:x + win].any(): continue
        if grass[y:y + win, x:x + win].mean() > 0.72: pools[0].append((y, x))
        elif path[y:y + win, x:x + win].mean() > 0.93: pools[1].append((y, x))
        elif plaza[y:y + win, x:x + win].mean() > 0.9: pools[2].append((y, x))
print({k: len(p) for k, p in pools.items()})
Rg = ndi.binary_dilation(R, iterations=72)
P, ov = 72, 14; st = P - ov
ramp = np.clip(np.minimum(np.arange(P) + 1, np.arange(P)[::-1] + 1) / ov, 0.02, 1); wk = np.outer(ramp, ramp)
def quilt(pool, seed, near):
    r_ = np.random.default_rng(seed)
    acc = np.zeros((H, W, 3), np.float32); ws = np.zeros((H, W), np.float32)
    for y in range(-P // 2, H, st):
        for x in range(-P // 2, W, st):
            y0, x0 = max(0, y), max(0, x); y1, x1 = min(H, y + P), min(W, x + P)
            if not Rg[y0:y1, x0:x1].any(): continue
            # prefer source windows near this spot (local tone)
            pp = pool[np.argsort([(py - y) ** 2 + (px - x) ** 2 for py, px in pool])[:near]] if near else pool
            sy, sx = pp[r_.integers(len(pp))]; oy, ox = r_.integers(0, win - P + 1, 2)
            pt = orig[sy + oy:sy + oy + P, sx + ox:sx + ox + P].astype(np.float32)
            py_, px_ = y0 - y, x0 - x; hh, ww = y1 - y0, x1 - x0
            acc[y0:y1, x0:x1] += pt[py_:py_ + hh, px_:px_ + ww] * wk[py_:py_ + hh, px_:px_ + ww, None]
            ws[y0:y1, x0:x1] += wk[py_:py_ + hh, px_:px_ + ww]
    return acc / np.maximum(ws, 1e-6)[..., None]
tex = {k: quilt(np.array(p), k + 1, 25) for k, p in pools.items() if len(p)}
oh = np.stack([ndi.gaussian_filter((cls == k).astype(np.float32), 3) for k in range(3)], -1)
oh /= np.maximum(oh.sum(-1, keepdims=True), 1e-6)
comp = sum(tex[k] * oh[..., k:k + 1] for k in tex)
ref = orig[ny, nx].astype(np.float32)
lo = lambda a: np.stack([ndi.gaussian_filter(a[..., k], 22) for k in range(3)], -1)
comp = comp + 0.85 * (lo(ref) - lo(comp))
pre = np.stack([ndi.gaussian_filter(ref[..., k], 1.5) for k in range(3)], -1)
dk = ndi.distance_transform_edt(R)
wedge = np.clip((dk - 1) / 5, 0, 1)[..., None]
nearF = ndi.binary_dilation(F | T, iterations=3) & R; wedge[nearF] = 1
fill = (pre * (1 - wedge) + comp * wedge).clip(0, 255).round().astype(np.uint8)
ground = gate_ground.copy(); ground[R] = fill[R]
assert np.array_equal(ground[~R & ~gate], orig[~R & ~gate])
Image.fromarray(ground).save(OUT + '/lang_khoi_dau_2800_ground.webp', 'WEBP', lossless=True, quality=100, method=6, exact=True)
np.save('R5.npy', R); np.save('own5.npy', own)
# ---------------- sprites
layers = []
leafc = ((h >= 30) & (h <= 85) & (s > 55)) | (((h >= 150) | (h <= 6)) & (s > 25) & (v > 150))
for i in sorted(keep):
    m = (own == i)
    ys, xs = np.nonzero(m)
    if len(ys) == 0: continue
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    # baseY: lowest footprint pixel of this object (own piece or directly below it, e.g. trunk under a canopy)
    fp = F[y0:min(H, y1 + int(0.4 * (y1 - y0)) + 12), x0:x1] & ndi.binary_dilation(m, iterations=3)[y0:min(H, y1 + int(0.4 * (y1 - y0)) + 12), x0:x1] if False else None
    piece = lab1 == i
    cols = slice(x0 + (x1 - x0) // 5, x1 - (x1 - x0) // 5 + 1)
    below = F[y0:min(H, y1 + 40), cols]
    fy = np.nonzero(below.any(1))[0]
    baseY = int(y0 + fy.max()) if len(fy) else int(y1 - 1)
    a = (m * 255).astype(np.uint8)[y0:y1, x0:x1]
    rgb = orig[y0:y1, x0:x1]
    fg = np.dstack([rgb, a]); fg[a == 0, :3] = 0
    name = 'obj_%04d.webp' % i
    Image.fromarray(fg, 'RGBA').save(OUT + '/objects/' + name, 'WEBP', lossless=True, quality=100, method=6, exact=True)
    lf = float(leafc[piece & ~T].mean()) if (piece & ~T).any() else 0
    layers.append(dict(file='objects/' + name, kind='canopy' if lf > 0.5 else 'structure', x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0), baseY=baseY))
layers.sort(key=lambda d: d['baseY'])
gate_meta = json.load(open(REPO + '/art-tests/maps/lang-gate-fg-v1/meta.json', encoding='utf-8'))
g = gate_meta['layers']['gate_fg']
layers.append(dict(file='../lang-gate-fg-v1/lang_gate_fg.webp', kind='gate', x=g['x'], y=g['y'], w=g['w'], h=g['h'], baseY=2546))
layers.sort(key=lambda d: d['baseY'])
json.dump(dict(map='lang_khoi_dau', world=[W, H], ground='lang_khoi_dau_2800_ground.webp', objects=layers), open(OUT + '/layers.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# verify: ground + all sprites == source (outside the gate's own soft edge)
c = ground.astype(np.float32)
for L in layers:
    if L['kind'] == 'gate':
        im_ = np.array(Image.open(REPO + '/art-tests/maps/lang-gate-fg-v1/lang_gate_fg.webp')).astype(np.float32)
    else:
        im_ = np.array(Image.open(OUT + '/' + L['file'])).astype(np.float32)
    al = im_[..., 3:4] / 255; sl = (slice(L['y'], L['y'] + L['h']), slice(L['x'], L['x'] + L['w']))
    c[sl] = im_[..., :3] * al + c[sl] * (1 - al)
err = np.abs(c - orig).max(2)
print('recon max err outside gate edge', float(err[~gate].max()), 'px>0', int((err[~gate] > 0).sum()))
np.save('recon_err.npy', err)
