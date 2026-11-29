"""Ground fill v5: path/grass layout from the real path edges above and below the gate, sharp texture quilting from
clean windows of this map (path pool + grass pool), Poisson blend of the whole hole. Bases stay painted."""
import cv2, numpy as np, json
from scipy import ndimage as ndi
im = cv2.cvtColor(cv2.imread('src.png'), cv2.COLOR_BGR2RGB); H, W = im.shape[:2]
M = cv2.imread('R.png', 0) > 0; K = cv2.imread('K.png', 0) > 0
hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
grass = (h >= 28) & (h <= 50) & (s > 70) & (v > 110)
path = (h >= 8) & (h <= 27) & (s > 35) & (v > 165)
pathS = ndi.binary_opening(ndi.binary_closing(path, iterations=4), iterations=3)
ys, xs = np.nonzero(M); Y0, Y1 = ys.min(), ys.max()
def edges(y):
    row = pathS[y, 1150:1650]; c = np.nonzero(row)[0] + 1150
    c = c[(c > 1180) & (c < 1620)]
    # longest run containing the centre column
    run = ndi.label(pathS[y, :])[0]; lid = run[y and 1403] if False else run[1403]
    cols = np.nonzero(run == lid)[0] if lid else np.array([1340, 1466])
    return cols.min(), cols.max()
top = np.mean([edges(y) for y in range(Y0 - 12, Y0 - 4)], 0)
bot = np.array([1342.0, 1464.0])                       # inner faces of the pillar bases (arch opening)
yb = 2506
print('path edges top', top, 'bottom', bot)
lay = np.zeros((H, W), float)
rng = np.random.default_rng(5)
noise = ndi.gaussian_filter(rng.standard_normal((H, W)), 6) * 22
for y in range(Y0, Y1 + 1):
    t = np.clip((y - (Y0 - 8)) / max(1, yb - (Y0 - 8)), 0, 1); t = t * t * (3 - 2 * t)
    l, r = top * (1 - t) + bot * t
    X = np.arange(W)
    lay[y] = ((X > l + noise[y]) & (X < r - noise[y, ::-1])).astype(float)
known0 = ~(M | K) & (grass | path)
dn, (ny, nx) = ndi.distance_transform_edt(~known0, return_indices=True)
near_lab = ndi.gaussian_filter(path[ny, nx].astype(float), 4)
wn = np.exp(-dn / 22.0)
lay = wn * near_lab + (1 - wn) * lay
lay = ndi.gaussian_filter(lay, 2.0)
avoid = ndi.binary_dilation(M | K, iterations=40)
win = 96; gpool, ppool = [], []
for y in range(0, H - win, 12):
    for x in range(0, W - win, 12):
        if avoid[y:y + win, x:x + win].any(): continue
        if grass[y:y + win, x:x + win].mean() > 0.78: gpool.append((y, x))
        if path[y:y + win, x:x + win].mean() > 0.93: ppool.append((y, x))
key = lambda p: (p[0] - 2420) ** 2 + (p[1] - 1400) ** 2
gpool = sorted(gpool, key=key)[:80]; ppool = sorted(ppool, key=key)[:80]
print('pools', len(gpool), len(ppool))
def quilt(pool, seed):
    r_ = np.random.default_rng(seed); P, ov = 72, 14; st = P - ov
    ramp = np.minimum(np.arange(P) + 1, np.arange(P)[::-1] + 1).astype(float); ramp = np.clip(ramp / ov, 0.02, 1)
    wk = np.outer(ramp, ramp)
    acc = np.zeros(im.shape, float); ws = np.zeros((H, W)); Mg = ndi.binary_dilation(M, iterations=P)
    for y in range(Y0 - P, Y1 + P, st):
        for x in range(xs.min() - P, xs.max() + P, st):
            y0, x0 = max(0, y), max(0, x); y1, x1 = min(H, y + P), min(W, x + P)
            if not Mg[y0:y1, x0:x1].any(): continue
            sy, sx = pool[r_.integers(len(pool))]; oy, ox = r_.integers(0, win - P + 1, 2)
            pt = im[sy + oy:sy + oy + P, sx + ox:sx + ox + P].astype(float)
            py, px = y0 - y, x0 - x; hh, ww = y1 - y0, x1 - x0
            acc[y0:y1, x0:x1] += pt[py:py + hh, px:px + ww] * wk[py:py + hh, px:px + ww, None]
            ws[y0:y1, x0:x1] += wk[py:py + hh, px:px + ww]
    return np.where((ws > 0)[..., None], acc / np.maximum(ws, 1e-6)[..., None], im.astype(float))
tG, tP = quilt(gpool, 1), quilt(ppool, 2)
ring = ndi.binary_dilation(M, iterations=16) & ~M & ~K
def tone(t, cls):
    r = im[ring & cls].astype(float); f = t[M]
    return (t - f.mean(0)) * np.clip(r.std(0) / np.maximum(f.std(0), 1), 0.7, 1.0) + r.mean(0)
tG, tP = tone(tG, grass), tone(tP, path)
p = np.clip((lay - 0.3) / 0.4, 0, 1)[..., None]
comp = tP * p + tG * (1 - p)
# low-frequency tone correction toward the surrounding ground (bases excluded)
kn = ~(M | K) & (grass | path)
_, (qy, qx) = ndi.distance_transform_edt(~kn, return_indices=True)
ref = im[qy, qx].astype(float)
lo = lambda a: np.stack([ndi.gaussian_filter(a[..., k], 22) for k in range(3)], -1)
comp = comp + 0.85 * (lo(ref) - lo(comp))
comp = comp.clip(0, 255).astype(np.uint8)
known = ~(M | K)
_, (jy, jx) = ndi.distance_transform_edt(~known, return_indices=True)
pre = im[jy, jx].astype(float)
pre = np.stack([ndi.gaussian_filter(pre[..., k], 1.5) for k in range(3)], -1)
dk = ndi.distance_transform_edt(~known)
wedge = np.clip((dk - 1) / 5, 0, 1)[..., None]
# next to the kept bases there is no ground ring: use texture directly there
nearK = ndi.binary_dilation(K, iterations=3) & M
wedge[nearK] = 1
res = (pre * (1 - wedge) + comp.astype(float) * wedge).clip(0, 255).round().astype(np.uint8)
out = im.copy(); out[M] = res[M]
assert np.array_equal(out[~M], im[~M])
cv2.imwrite('fill8.png', cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
v = cv2.cvtColor(out, cv2.COLOR_RGB2BGR)[2230:2620, 1120:1680]
cv2.imwrite('v8.png', cv2.resize(v, None, fx=1.4, fy=1.4))
