"""v4 footprints. Object mask from obj1 (obj_lab>0). Inside objects: leaf (canopy, overhead) vs non-leaf (trunk, wall, rock,
pole, fence). A non-leaf part blocks only in a band at its bottom and only if that bottom touches open ground.
Canopy never blocks; small isolated leaf clumps (bushes) block like low props. Canopies with no trunk found get a trunk
ellipse at the bottom centre. Terrain (cliffs, river banks, map-edge forest) keeps the old collision."""
import cv2, numpy as np, json
from scipy import ndimage as ndi
im = cv2.cvtColor(cv2.imread('src.png'), cv2.COLOR_BGR2RGB); H, W = im.shape[:2]
hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
lab1 = np.load('obj_lab.npy'); water = np.load('water.npy')
obj = lab1 > 0
leafc = ((h >= 30) & (h <= 85) & (s > 55)) | (((h >= 150) | (h <= 6)) & (s > 25) & (v > 150))
leaf = obj & (ndi.uniform_filter(leafc.astype(float), 7) > 0.5)
leaf = ndi.binary_opening(leaf, iterations=2) & obj
nonl = obj & ~leaf
nonl = ndi.binary_opening(nonl, iterations=1)
comp, nc = lab1, int(lab1.max())
csl = ndi.find_objects(comp)
# terrain components: touch the map edge, huge, or mostly gray cliff / river bank
terrain = np.zeros(nc + 1, bool)
wd = ndi.binary_dilation(water, iterations=8)
for i, sl in enumerate(csl, 1):
    m = comp[sl] == i; a = m.sum(); hh, ww = m.shape
    edge = sl[0].start <= 2 or sl[1].start <= 2 or sl[0].stop >= H - 2 or sl[1].stop >= W - 2
    grayf = ((s[sl] < 45) & m).sum() / a; nearw = (wd[sl] & m).sum() / a
    if edge or a > 60000 or (grayf > 0.5 and a > 20000) or nearw > 0.25: terrain[i] = True
T = terrain[comp] & obj
F = np.zeros((H, W), bool)
ll0, _ = ndi.label(leaf & ~T); lsz = ndi.sum(np.ones_like(ll0), ll0, range(1, ll0.max() + 1))
canopy_big = np.isin(ll0, 1 + np.nonzero(lsz >= 3500)[0])
openish = ~obj | (leaf & ~canopy_big)                                   # ground, or low bushes/flowers at a base
below_open = np.zeros((H, W), bool); below_open[:-1] = openish[1:]
gray_px = (s < 45)
K = 40
nl, nn = ndi.label(nonl & ~T)
for i, sl in enumerate(ndi.find_objects(nl), 1):
    m = nl[sl] == i; a = m.sum()
    if a < 120: continue
    hh, ww = m.shape
    touch = (below_open[sl] & m).sum(); grayf = (gray_px[sl] & m).sum() / a
    if touch < max(4, 0.15 * ww) and grayf < 0.4: continue
    depth = int(max(8, min(0.5 * hh, 0.35 * ww + 10)))
    bot = np.where(m.any(0), hh - 1 - np.argmax(m[::-1], 0), -1)
    lbot = ndi.maximum_filter1d(bot, 2 * K + 1, mode='constant', cval=-1)   # contact line: lowest point nearby
    rows = np.arange(hh)[:, None]
    f = m & (rows >= (lbot - depth)[None, :]) & (bot >= 0)[None, :]
    f = ndi.binary_closing(f, structure=np.ones((1, 9))) & m
    F[sl] |= f
# --- leaf blobs: bushes block, canopies only through trunks
ll, ln = ndi.label(leaf & ~T); trunks_added = 0; bushes = 0; canopies = 0
for i, sl in enumerate(ndi.find_objects(ll), 1):
    m = ll[sl] == i; a = m.sum(); hh, ww = m.shape
    if a < 150: continue
    if a < 3500 and hh < 75:                                           # bush / hedge: low, blocks at its base
        bushes += 1
        depth = int(max(8, 0.55 * hh)); bot = np.where(m.any(0), hh - 1 - np.argmax(m[::-1], 0), -1)
        f = np.zeros_like(m)
        for c in range(ww):
            if bot[c] >= 0: f[max(0, bot[c] - depth):bot[c] + 1, c] = True
        F[sl] |= f & m; continue
    canopies += 1
    # trunk under this canopy already found? look in a box below the canopy's lower third
    y0, x0 = sl[0].start, sl[1].start
    by0, by1 = y0 + int(0.6 * hh), min(H, y0 + hh + int(0.35 * hh) + 10)
    bx0, bx1 = x0 + int(0.2 * ww), x0 + int(0.8 * ww)
    if F[by0:by1, bx0:bx1].sum() > 60: continue
    cols = m[int(0.7 * hh):].sum(0); cx = x0 + int(np.average(np.arange(ww), weights=cols + 1e-3))
    by = y0 + hh - 1 - np.argmax(m[::-1, cx - x0]) if m[:, cx - x0].any() else y0 + hh - 1
    rw = max(8, int(0.11 * ww)); rh = max(7, int(0.06 * hh))
    yy, xx = np.ogrid[:H, :W]
    e = ((xx - cx) / rw) ** 2 + ((yy - (by - rh)) / rh) ** 2 <= 1
    F |= e; trunks_added += 1
np.save('F4.npy', F); np.save('T4.npy', T); np.save('leaf4.npy', leaf)
print('canopies', canopies, 'trunks guessed', trunks_added, 'bushes', bushes, 'foot px', int(F.sum()))
OV = obj & ~F & ~T
ov = im.astype(float).copy()
ov[OV] = ov[OV] * 0.55 + np.array([220, 0, 220]) * 0.45
ov[F] = ov[F] * 0.3 + np.array([255, 230, 0]) * 0.7
ov[T] = ov[T] * 0.5 + 50
cv2.imwrite('ov4.jpg', cv2.cvtColor(cv2.resize(ov.clip(0, 255).astype(np.uint8), (1400, 1400), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
for nm, (x, y) in {'w': (0, 1100), 'c': (900, 1500), 'n': (1000, 0)}.items():
    cv2.imwrite('ov4_%s.jpg' % nm, cv2.cvtColor(ov.clip(0, 255).astype(np.uint8)[y:y + 900, x:x + 1000], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
