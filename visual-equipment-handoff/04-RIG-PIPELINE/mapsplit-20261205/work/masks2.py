import json, numpy as np, cv2, os
from PIL import Image
from scipy import ndimage

im = Image.open('bang1_orig.png').convert('RGB')
arr = np.asarray(im)
H, W = 2244, 2804
manF = json.load(open('propsF_manifest.json'))

def grabcut(win_rgb, seed_mask, dil_pr=5, ero_fg=2, bg_dist=26):
    h, w = seed_mask.shape
    gc = np.full((h, w), cv2.GC_PR_BGD, dtype=np.uint8)
    dist = ndimage.distance_transform_edt(~seed_mask)
    gc[dist > bg_dist] = cv2.GC_BGD
    gc[:3, :] = cv2.GC_BGD; gc[-3:, :] = cv2.GC_BGD; gc[:, :3] = cv2.GC_BGD; gc[:, -3:] = cv2.GC_BGD
    pr = ndimage.binary_dilation(seed_mask, iterations=dil_pr)
    gc[pr & (gc != cv2.GC_BGD)] = cv2.GC_PR_FGD
    fg = ndimage.binary_erosion(seed_mask, iterations=ero_fg) if ero_fg else seed_mask
    if fg.sum() < 10: fg = seed_mask
    gc[fg] = cv2.GC_FGD
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(win_rgb, gc, None, bgd, fgd, 5, cv2.GC_INIT_WITH_MASK)
    out = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), True, False)
    # keep components overlapping seed
    lab, n = ndimage.label(out)
    keep = set(np.unique(lab[seed_mask])) - {0}
    out = np.isin(lab, list(keep)) if keep else seed_mask
    out = ndimage.binary_fill_holes(out)
    return out

os.makedirs('masks2', exist_ok=True)
prop_masks = []
for gi, g in enumerate(manF):
    bx0, by0, bx1, by1 = g['bbox']
    p = Image.open(g['file']); seed = np.asarray(p)[..., 3] > 40
    m = 14
    wx0, wy0 = max(0, bx0-m), max(0, by0-m); wx1, wy1 = min(W, bx1+m), min(H, by1+m)
    win_rgb = arr[wy0:wy1, wx0:wx1]
    sm = np.zeros((wy1-wy0, wx1-wx0), dtype=bool); sm[by0-wy0:by1-wy0, bx0-wx0:bx1-wx0] = seed
    out = grabcut(win_rgb, sm)
    full = np.zeros((H, W), dtype=bool); full[wy0:wy1, wx0:wx1] = out
    prop_masks.append(full)
    np.save(f'masks2/prop_{gi:02d}.npy', full)
    if gi % 20 == 0: print('prop', gi, 'seed', int(seed.sum()), '->', int(out.sum()))
json.dump([int(m.sum()) for m in prop_masks], open('masks2/prop_sizes.json', 'w'))

# bridges
f = arr.astype(np.float32) / 255.0
R, G, B = f[..., 0], f[..., 1], f[..., 2]
wood = (R > 0.30) & (G > 0.15) & (B < 0.45) & (R > B + 0.08) & (R >= G - 0.02) & (R < 0.92)
wlab, wn = ndimage.label(wood)
wsizes = ndimage.sum_labels(np.ones_like(wlab, dtype=np.float32), wlab, np.arange(1, wn+1))
expected = {'B1': (1133, 556), 'B2': (805, 1703), 'B3': (2075, 1692), 'B4': (817, 1246),
            'B5': (2086, 1158), 'B6': (1656, 323), 'B7': (519, 934)}
bdata = {}
for name, (ex, ey) in expected.items():
    best, bd = None, 1e9
    for l in range(1, wn+1):
        if wsizes[l-1] < 1500: continue
        ys, xs = np.where(wlab == l)
        d = (xs.mean()-ex)**2 + (ys.mean()-ey)**2
        if d < bd: bd, best = d, l
    seed = ndimage.binary_fill_holes(wlab == best)
    ys, xs = np.where(seed)
    m = 16
    wx0, wy0 = max(0, xs.min()-m), max(0, ys.min()-m); wx1, wy1 = min(W, xs.max()+1+m), min(H, ys.max()+1+m)
    sm = seed[wy0:wy1, wx0:wx1]
    out = grabcut(arr[wy0:wy1, wx0:wx1], sm, dil_pr=4, ero_fg=1, bg_dist=20)
    full = np.zeros((H, W), dtype=bool); full[wy0:wy1, wx0:wx1] = out
    np.save(f'masks2/bridge_{name}.npy', full)
    bdata[name] = int(full.sum())
    print(name, 'seed', int(seed.sum()), '->', int(full.sum()))
print('done')
