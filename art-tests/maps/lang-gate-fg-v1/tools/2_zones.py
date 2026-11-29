"""Gate split for lang_khoi_dau: hole = gate pixels that are NOT ground-contact bases; filled with path / grass
texture sampled from this same map (two pools), label chosen from the nearest surrounding ground, tone-matched."""
import cv2, numpy as np, json
from scipy import ndimage as ndi
im = cv2.cvtColor(cv2.imread('src.png'), cv2.COLOR_BGR2RGB); H, W = im.shape[:2]
m = cv2.imread('mask_hard.png', 0) > 0
yy, xx = np.ogrid[:H, :W]; m |= (yy - 2302) ** 2 + (xx - 1210) ** 2 <= 25   # stray dark speck of the left spike
cv2.imwrite('mask_final.png', (m * 255).astype(np.uint8))
# ground-contact bases (obstacles) stay painted in the ground layer
BASES = {"left_banner_base": (1174, 2482, 1284, 2570), "left_pillar_base": (1268, 2506, 1342, 2549),
         "right_pillar_base": (1462, 2506, 1527, 2547), "right_banner_base": (1520, 2483, 1630, 2579)}
rect = np.zeros((H, W), bool)
for x0, y0, x1, y1 in BASES.values(): rect[y0:y1, x0:x1] = True
K = m & rect
M = ndi.binary_dilation(m, iterations=3) & ~K           # repaint zone (gate pixels + 3 px halo), bases excluded
# don't repaint halo pixels that lie beside the kept bases but outside the gate (keeps original grass there)
M &= ~(rect & ~m)
hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
grass = (h >= 28) & (h <= 50) & (s > 70) & (v > 110)
path = (h >= 8) & (h <= 27) & (s > 35) & (v > 165)
avoid = ndi.binary_dilation(M | K, iterations=40)
win = 112; gpool, ppool = [], []
for y in range(0, H - win, 16):
    for x in range(0, W - win, 16):
        if avoid[y:y + win, x:x + win].any(): continue
        if grass[y:y + win, x:x + win].mean() > 0.80: gpool.append((y, x))
        if path[y:y + win, x:x + win].mean() > 0.88: ppool.append((y, x))
print('pools grass', len(gpool), 'path', len(ppool))
# prefer pool windows near the gate (same lighting / scale of stones)
def near(pool, cy=2420, cx=1400, n=60):
    pool = sorted(pool, key=lambda p: (p[0] - cy) ** 2 + (p[1] - cx) ** 2); return pool[:n]
gpool, ppool = near(gpool), near(ppool)
rng = np.random.default_rng(11)
def synth(pool):
    P, st = 80, 40
    g = np.exp(-((np.arange(P) - P / 2) ** 2) / (2 * (P / 4) ** 2)); wk = np.outer(g, g)
    acc = np.zeros(im.shape, float); ws = np.zeros((H, W))
    Mg = ndi.binary_dilation(M, iterations=P // 2)
    for y in range(-P // 2, H, st):
        for x in range(-P // 2, W, st):
            y0, x0 = max(0, y), max(0, x); y1, x1 = min(H, y + P), min(W, x + P)
            if y1 <= y0 or x1 <= x0 or not Mg[y0:y1, x0:x1].any(): continue
            sy, sx = pool[rng.integers(len(pool))]; oy, ox = rng.integers(0, win - P + 1, 2)
            patch = im[sy + oy:sy + oy + P, sx + ox:sx + ox + P].astype(float)
            py, px = y0 - y, x0 - x; hh, ww = y1 - y0, x1 - x0
            acc[y0:y1, x0:x1] += patch[py:py + hh, px:px + ww] * wk[py:py + hh, px:px + ww, None]
            ws[y0:y1, x0:x1] += wk[py:py + hh, px:px + ww]
    return np.where((ws > 0)[..., None], acc / np.maximum(ws, 1e-6)[..., None], im.astype(float))
texG, texP = synth(gpool), synth(ppool)
# label inside hole from the nearest known ground pixel (path=1, grass=0), smoothed for a soft natural edge
known = ~(M | K) & (grass | path)
_, (iy, ix) = ndi.distance_transform_edt(~known, return_indices=True)
lab = path[iy, ix].astype(float)
lab = ndi.gaussian_filter(lab, 9)
lab = np.where(M, lab, path.astype(float))
p = np.clip((lab - 0.35) / 0.3, 0, 1)[..., None]
# tone-match each texture to the ring of its own class around the hole
ring = ndi.binary_dilation(M, iterations=18) & ~M & ~K
def tone(tex, cls):
    r = im[ring & cls].astype(float); f = tex[M]
    return (tex - f.mean(0)) * np.clip(r.std(0) / np.maximum(f.std(0), 1), 0.6, 1.0) + r.mean(0)
texG, texP = tone(texG, grass), tone(texP, path)
fill = texP * p + texG * (1 - p)
# 5 px from the hole edge: blend from nearest-ground prefill into the texture
_, (jy, jx) = ndi.distance_transform_edt(M, return_indices=True)
pre = im[jy, jx].astype(float)
pre = np.stack([ndi.gaussian_filter(pre[..., k], 2) for k in range(3)], -1)
wedge = np.clip(ndi.distance_transform_edt(M) / 5, 0, 1)[..., None]
fill = pre * (1 - wedge) + fill * wedge
ground = im.copy(); ground[M] = fill[M].clip(0, 255).round().astype(np.uint8)
assert np.array_equal(ground[~M], im[~M])
cv2.imwrite('R.png', (M * 255).astype(np.uint8)); cv2.imwrite('K.png', (K * 255).astype(np.uint8))
cv2.imwrite('fill3.png', cv2.cvtColor(ground, cv2.COLOR_RGB2BGR))
json.dump(BASES, open('bases.json', 'w'))
v = cv2.cvtColor(ground, cv2.COLOR_RGB2BGR)[2230:2620, 1120:1680]
cv2.imwrite('v3.png', cv2.resize(v, None, fx=1.4, fy=1.4))
print('repainted px', int(M.sum()), 'kept base px', int(K.sum()))
