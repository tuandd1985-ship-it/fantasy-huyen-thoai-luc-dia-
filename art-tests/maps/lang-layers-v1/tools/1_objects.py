"""Step 1: ground / water / object masks + object instances + class, for lang_khoi_dau. Writes obj_lab.npy, objs.json, ov1.jpg"""
import cv2, numpy as np, json
from scipy import ndimage as ndi
from skimage.segmentation import watershed
from skimage.feature import peak_local_max
im = cv2.cvtColor(cv2.imread('src.png'), cv2.COLOR_BGR2RGB); H, W = im.shape[:2]
hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
vb = ndi.uniform_filter(v.astype(float), 9)
grass = (h >= 28) & (h <= 52) & (s > 60) & (v > 120) & (vb > 135)
path = (h >= 8) & (h <= 27) & (s > 30) & (v > 160)
gray = (s < 50) & (v > 140)
gl, n = ndi.label(ndi.binary_opening(gray, iterations=2)); sz = ndi.sum(np.ones_like(gl), gl, range(1, n + 1))
plaza = np.isin(gl, 1 + np.nonzero(sz > 20000)[0])
water = (h >= 88) & (h <= 112) & (s > 90) & (v > 120)
water = ndi.binary_opening(water, iterations=2)
wl, n = ndi.label(water); sz = ndi.sum(np.ones_like(wl), wl, range(1, n + 1)); water = np.isin(wl, 1 + np.nonzero(sz > 3000)[0])
ground = grass | path | plaza
# majority clean: small specks of ground inside objects and flower specks inside grass
gs = ndi.uniform_filter(ground.astype(float), 7) > 0.5
obj = ~gs & ~ndi.binary_dilation(water, iterations=2)
obj = ndi.binary_opening(obj, iterations=2)
obj = ndi.binary_fill_holes(obj)
ol, n = ndi.label(obj); sz = ndi.sum(np.ones_like(ol), ol, range(1, n + 1)); obj = np.isin(ol, 1 + np.nonzero(sz > 400)[0])
# split merged clusters with watershed
dt = ndi.distance_transform_edt(obj)
pk = peak_local_max(dt, min_distance=34, threshold_abs=10, labels=ndi.label(obj)[0])
mk = np.zeros((H, W), np.int32); mk[pk[:, 0], pk[:, 1]] = np.arange(1, len(pk) + 1)
lab = watershed(-dt, mk, mask=obj)
# orphan components without a peak
rest = obj & (lab == 0); rl, rn = ndi.label(rest); lab[rest] = rl[rest] + lab.max()
lab, _, _ = __import__('skimage.segmentation', fromlist=['relabel_sequential']).relabel_sequential(lab)
np.save('obj_lab.npy', lab.astype(np.int32)); np.save('water.npy', water); np.save('ground.npy', gs)
leaf = (((h >= 30) & (h <= 80) & (s > 60)) | (((h >= 150) | (h <= 6)) & (s > 25) & (v > 150)))
blue = (h >= 100) & (h <= 130) & (s > 80)
stripe = ((h <= 6) | (h >= 170)) & (s > 120)
grayo = (s < 45)
brown = (h >= 5) & (h <= 25) & (s > 80) & (v > 60) & (v < 200)
objs = []
sl = ndi.find_objects(lab)
for i, s_ in enumerate(sl, 1):
    m = lab[s_] == i; a = int(m.sum())
    if a < 400: continue
    y0, x0 = s_[0].start, s_[1].start; hh, ww = m.shape
    f = lambda k: float(k[s_][m].mean())
    fr = dict(leaf=f(leaf), blue=f(blue), stripe=f(stripe), gray=f(grayo), brown=f(brown))
    nearw = float(ndi.binary_dilation(water, iterations=6)[s_][m].mean())
    edge = x0 <= 2 or y0 <= 2 or x0 + ww >= W - 2 or y0 + hh >= H - 2
    objs.append(dict(id=i, bbox=[int(x0), int(y0), int(ww), int(hh)], area=a, edge=bool(edge), nearw=round(nearw, 3), **{k: round(v_, 3) for k, v_ in fr.items()}))
json.dump(objs, open('objs.json', 'w'), indent=0)
print(len(objs), 'objects')
rng = np.random.default_rng(0); col = rng.integers(40, 255, (lab.max() + 1, 3)); col[0] = 0
ov = (im * 0.45 + col[lab] * 0.55 * (lab > 0)[..., None] + im * 0.55 * (lab == 0)[..., None]).astype(np.uint8)
ov[water] = (ov[water] * 0.5 + np.array([0, 0, 255]) * 0.5).astype(np.uint8)
cv2.imwrite('ov1.jpg', cv2.cvtColor(cv2.resize(ov, (1400, 1400), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
