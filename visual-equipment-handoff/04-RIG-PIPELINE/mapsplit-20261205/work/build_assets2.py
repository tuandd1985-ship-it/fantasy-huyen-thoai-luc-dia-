import json, numpy as np, os, cv2
from PIL import Image, ImageFilter
from scipy import ndimage

os.makedirs('out2/parts', exist_ok=True)
im = Image.open('bang1_orig.png').convert('RGB')
arr = np.asarray(im)
H, W = 2244, 2804
manF = json.load(open('propsF_manifest.json'))
prop_masks = [np.load(f'masks2/prop_{gi:02d}.npy') for gi in range(len(manF))]
BNAMES = ['B1','B2','B3','B4','B5','B6','B7']
bridge_masks = {n: np.load(f'masks2/bridge_{n}.npy') for n in BNAMES}

# ---------- inpaint ----------
inmask = np.zeros((H, W), dtype=bool)
for m in prop_masks: inmask |= m
for m in bridge_masks.values(): inmask |= ndimage.binary_dilation(m, iterations=3)
inmask = ndimage.binary_dilation(inmask, iterations=2)
print('inpaint px:', int(inmask.sum()), f"({inmask.mean()*100:.1f}%)")
clean_arr = cv2.inpaint(arr, inmask.astype(np.uint8), 4, cv2.INPAINT_TELEA)
clean = Image.fromarray(clean_arr)
clean.save('out2/clean_ground.webp', quality=88)
print('clean ground:', os.path.getsize('out2/clean_ground.webp'))
np.save('inmask2.npy', inmask)

# ---------- parts ----------
def octagon_poly(mask, bx0, by0):
    ys, xs = np.where(mask)
    if len(ys) < 20: return None
    cx, cy = xs.mean(), ys.mean()
    pts = []
    for k in range(8):
        a0, a1 = k*np.pi/4 - np.pi/8, k*np.pi/4 + np.pi/8
        ang = np.arctan2(ys-cy, xs-cx); rad = np.hypot(xs-cx, ys-cy)
        sel = (ang >= a0) & (ang < a1)
        if sel.any():
            i = np.argmax(np.where(sel, rad, -1))
            pts.append([int(xs[i]+bx0), int(ys[i]+by0)])
    return pts if len(pts) >= 5 else None

parts_manifest, objects = [], []
kcounter = [2001]
def next_key(name):
    k = f'k{kcounter[0]}'; kcounter[0] += 1
    return k, name
def save_part(crop, nm, w, h):
    fn = f'out2/parts/{nm}.webp'
    crop.save(fn, quality=86)
    parts_manifest.append({'key': None, 'name': nm, 'file': fn, 'w': w, 'h': h})

shadow_img = Image.new('RGBA', (160, 80), (0, 0, 0, 0))
yy, xx = np.mgrid[0:80, 0:160]
d2 = ((xx-80)/78)**2 + ((yy-40)/38)**2
sa = np.clip(1-d2, 0, 1) ** 1.6 * 110
shadow_img.putalpha(Image.fromarray(sa.astype(np.uint8)))
shadow_img.save('out2/parts/bang1_shadow.webp', quality=86)
_, sname = next_key('bang1_shadow')
parts_manifest.append({'key': None, 'name': sname, 'file': 'out2/parts/bang1_shadow.webp', 'w': 160, 'h': 80})

for gi, g in enumerate(manF):
    full = prop_masks[gi]
    ys, xs = np.where(full)
    bx0, bx1, by0, by1 = int(xs.min()), int(xs.max())+1, int(ys.min()), int(ys.max())+1
    w, h = bx1-bx0, by1-by0
    mask = full[by0:by1, bx0:bx1]
    g['bbox2'] = [bx0, by0, bx1, by1]
    base_name = f'bang1_p{gi:02d}'
    anchor = [int(bx0 + w//2), int(by1)]
    parts = []
    band = mask[int(h*0.8):, :]
    cols = np.where(band.any(axis=0))[0]
    bw = int(cols.max()-cols.min()+1) if len(cols) else w//2
    shw = int(np.clip(bw*1.15, 30, 190)); shh = int(shw*0.42)
    parts.append([sname, int(anchor[0]-shw//2), int(by1-shh*0.72), shw, shh, 0])
    rgb = im.crop((bx0, by0, bx1, by1)).convert('RGBA')
    if h >= 70:
        split = int(h*0.50); ovl = int(h*0.62)
        lower = np.zeros_like(mask); lower[split:, :] = mask[split:, :]
        upper = np.zeros_like(mask); upper[:ovl, :] = mask[:ovl, :]
        for sub, suffix in ((lower, 'lo'), (upper, 'hi')):
            ys2, xs2 = np.where(sub)
            if len(ys2) < 30: continue
            sx0, sx1, sy0, sy1 = int(xs2.min()), int(xs2.max())+1, int(ys2.min()), int(ys2.max())+1
            crop = rgb.crop((sx0, sy0, sx1, sy1))
            a = Image.fromarray((sub[sy0:sy1, sx0:sx1]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
            crop.putalpha(a)
            _, nm = next_key(f'{base_name}_{suffix}')
            save_part(crop, nm, sx1-sx0, sy1-sy0)
            parts.append([nm, bx0+sx0, by0+sy0, sx1-sx0, sy1-sy0, 1 if suffix == 'lo' else 2])
        poly = octagon_poly(upper, bx0, by0)
    else:
        crop = rgb.copy()
        a = Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
        crop.putalpha(a)
        _, nm = next_key(base_name)
        save_part(crop, nm, w, h)
        parts.append([nm, bx0, by0, w, h, 1])
        poly = None
    objects.append({'a': anchor, 'p': parts, 'o': poly, 'src': g['src'], 'clusters': g['clusters'], 'gi': gi})

bridge_info = {}
rgb_full = im.convert('RGBA')
for name in BNAMES:
    mask = bridge_masks[name]
    ys, xs = np.where(mask)
    cx, cy = xs.mean(), ys.mean()
    pts = np.stack([xs-cx, ys-cy]).astype(np.float64)
    cov = np.cov(pts)
    evals, evecs = np.linalg.eigh(cov)
    axis = evecs[:, np.argmax(evals)]
    if axis[0] < 0: axis = -axis
    perp = np.array([-axis[1], axis[0]])
    if perp[1] < 0: perp = -perp
    t = pts.T @ perp; s = pts.T @ axis
    T = np.percentile(np.abs(t), 99); S = np.percentile(np.abs(s), 99)
    tlo, thi = np.percentile(t, 0.5), np.percentile(t, 99.5)
    u = (t - tlo) / max(1.0, (thi - tlo))   # 0 = far (north) edge, 1 = near (south) edge
    deck = np.zeros((H, W), dtype=bool); deck[ys, xs] = (u >= 0.16) & (u <= 0.84)
    rback = np.zeros((H, W), dtype=bool); rback[ys, xs] = u < 0.34
    rfront = np.zeros((H, W), dtype=bool); rfront[ys, xs] = u > 0.66
    by0, by1, bx0, bx1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())
    def part_sprite(sub, nm):
        ys2, xs2 = np.where(sub)
        sx0, sx1, sy0, sy1 = int(xs2.min()), int(xs2.max())+1, int(ys2.min()), int(ys2.max())+1
        crop = rgb_full.crop((sx0, sy0, sx1, sy1))
        a = Image.fromarray((sub[sy0:sy1, sx0:sx1]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
        crop.putalpha(a)
        _, n2 = next_key(nm)
        save_part(crop, nm, sx1-sx0, sy1-sy0)
        return [nm, sx0, sy0, sx1-sx0, sy1-sy0], (sx0, sy0, sx1, sy1)
    dn = name.lower()
    deck_p, deck_bb = part_sprite(deck, f'bang1_{dn}_deck')
    rb_p, rb_bb = part_sprite(rback, f'bang1_{dn}_railb')
    rf_p, rf_bb = part_sprite(rfront, f'bang1_{dn}_railf')
    shw2 = int(np.clip(S*1.55, 120, 260)); shh2 = int(shw2*0.30)
    objects.append({'a': [int(cx), int(deck_bb[1])], 'p': [[sname, int(cx-shw2//2), int(cy-shh2//2+T*0.30), shw2, shh2, 0],
                                                            [deck_p[0], deck_p[1], deck_p[2], deck_p[3], deck_p[4], 0],
                                                            [rb_p[0], rb_p[1], rb_p[2], rb_p[3], rb_p[4], 1]], 'o': None, 'src': dn+'_A'})
    objects.append({'a': [int(cx), int(rf_bb[3])], 'p': [[rf_p[0], rf_p[1], rf_p[2], rf_p[3], rf_p[4], 1]], 'o': None, 'src': dn+'_B'})
    corridor_w = float(np.clip(0.66*2*T, 64, 92))
    bridge_info[name] = {'cx': float(cx), 'cy': float(cy), 'axis': [float(axis[0]), float(axis[1])],
                         'half_len': float(S+26), 'corridor_w': corridor_w, 'T': float(T), 'S': float(S),
                         'bbox': [bx0, by0, bx1, by1]}
for i, p in enumerate(parts_manifest): p['key'] = f'k{2001+i}'
json.dump({'parts': parts_manifest, 'objects': objects, 'bridges': bridge_info, 'propsF': manF},
          open('out2/objects.json', 'w'), indent=1)
print('objects:', len(objects), 'parts:', len(parts_manifest), 'total bytes:', sum(os.path.getsize(p['file']) for p in parts_manifest))
