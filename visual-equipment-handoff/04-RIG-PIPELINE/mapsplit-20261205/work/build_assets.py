import json, numpy as np, os
from PIL import Image, ImageFilter
from scipy import ndimage

os.makedirs('out/parts', exist_ok=True)
im = Image.open('bang1_orig.png').convert('RGB')
arr = np.asarray(im)
H, W = 2244, 2804
lab = np.load('prop_labels.npy')
cluster_comps = {int(k): v for k, v in json.load(open('cluster_comps.json')).items()}
clusters = json.load(open('grid_clusters.json'))
manF = json.load(open('propsF_manifest.json'))

# ---------- rebuild prop masks ----------
prop_masks = []
for g in manF:
    bx0, by0, bx1, by1 = g['bbox']
    p = Image.open(g['file'])
    alpha = np.asarray(p)[..., 3] > 40
    full = np.zeros((H, W), dtype=bool); full[by0:by1, bx0:bx1] = alpha
    prop_masks.append(full)

# ---------- bridges ----------
f = arr.astype(np.float32) / 255.0
R, G, B = f[..., 0], f[..., 1], f[..., 2]
wood = (R > 0.30) & (G > 0.15) & (B < 0.45) & (R > B + 0.08) & (R >= G - 0.02) & (R < 0.92)
wlab, wn = ndimage.label(wood)
wsizes = ndimage.sum_labels(np.ones_like(wlab, dtype=np.float32), wlab, np.arange(1, wn+1))
expected = {'B1': (1133, 556), 'B2': (805, 1703), 'B3': (2075, 1692), 'B4': (817, 1246),
            'B5': (2086, 1158), 'B6': (1656, 323), 'B7': (519, 934)}
bridges = {}
for name, (ex, ey) in expected.items():
    best, bd = None, 1e9
    for l in range(1, wn+1):
        if wsizes[l-1] < 1500: continue
        ys, xs = np.where(wlab == l)
        cx, cy = xs.mean(), ys.mean()
        d = (cx-ex)**2 + (cy-ey)**2
        if d < bd: bd, best = d, l
    mask = wlab == best
    mask = ndimage.binary_fill_holes(mask)
    bridges[name] = {'mask': mask, 'comp': int(best)}
    print(name, 'comp', best, 'px', int(mask.sum()))

# ---------- inpaint mask ----------
inmask = np.zeros((H, W), dtype=bool)
for m in prop_masks: inmask |= m
for b in bridges.values(): inmask |= ndimage.binary_dilation(b['mask'], iterations=3)
inmask = ndimage.binary_dilation(inmask, iterations=2)
print('inpaint px:', int(inmask.sum()), f"({inmask.mean()*100:.1f}%)")
np.save('inmask.npy', inmask)

# ---------- inpaint (multi-scale Jacobi diffusion) ----------
def diffuse(imgf, mask, iters):
    out = imgf.copy()
    # init masked with global mean of unmasked
    out[mask] = imgf[~mask].mean(axis=0)
    for _ in range(iters):
        acc = np.zeros_like(out); cnt = np.zeros(mask.shape, dtype=np.float32)
        for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
            sh = np.roll(out, (dy, dx), axis=(0, 1)); acc += sh; cnt += 1
        avg = acc / 4.0
        out[mask] = avg[mask]
    return out

small = np.asarray(im.resize((701, 561), Image.BILINEAR)).astype(np.float32)
smask = inmask[::4, ::4]
filled_s = diffuse(small, smask, 500)
base = np.asarray(Image.fromarray(filled_s.astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)
full = arr.astype(np.float32)
full[inmask] = base[inmask]
full = diffuse(full, inmask, 60)
rng = np.random.default_rng(7)
noise = rng.normal(0, 1.6, (H, W, 1)).astype(np.float32)
full[inmask] = np.clip(full[inmask] + noise[inmask], 0, 255)
clean = Image.fromarray(full.astype(np.uint8))
clean.save('out/clean_ground.webp', quality=88)
print('clean ground saved', os.path.getsize('out/clean_ground.webp'))

# ---------- prop parts ----------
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

def save_part(rgba_crop, key):
    fn = f'out/parts/{key}.webp'
    rgba_crop.save(fn, quality=86)
    return os.path.getsize(fn)

parts_manifest = []   # {key, w, h}
objects = []          # MAP_OBJECTS entries
footprints = []       # (mask) for grid build
kcounter = [2001]
def next_key(name):
    k = f'k{kcounter[0]}'; kcounter[0] += 1
    return k, name

shadow_img = Image.new('RGBA', (160, 80), (0, 0, 0, 0))
sa = np.zeros((80, 160), dtype=np.float32)
yy, xx = np.mgrid[0:80, 0:160]
d2 = ((xx-80)/78)**2 + ((yy-40)/38)**2
sa = np.clip(1-d2, 0, 1) ** 1.6 * 110
shadow_img.putalpha(Image.fromarray(sa.astype(np.uint8)))
shadow_img.save('out/parts/bang1_shadow.webp', quality=86)
sk, sname = next_key('bang1_shadow')
parts_manifest.append({'key': sk, 'name': sname, 'file': 'out/parts/bang1_shadow.webp', 'w': 160, 'h': 80})

for gi, g in enumerate(manF):
    bx0, by0, bx1, by1 = g['bbox']; w, h = bx1-bx0, by1-by0
    mask = prop_masks[gi][by0:by1, bx0:bx1]
    footprints.append({'mask': prop_masks[gi], 'bbox': g['bbox']})
    base_name = f'bang1_p{gi:02d}'
    anchor = [int(bx0 + w//2), int(by1)]
    parts = []
    # shadow: width ~ base width of mask bottom band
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
            ys, xs = np.where(sub)
            if len(ys) < 30: continue
            sx0, sx1, sy0, sy1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
            crop = rgb.crop((sx0, sy0, sx1, sy1))
            a = Image.fromarray((sub[sy0:sy1, sx0:sx1]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
            crop.putalpha(a)
            key, nm = next_key(f'{base_name}_{suffix}')
            save_part(crop, nm)
            parts_manifest.append({'key': key, 'name': nm, 'file': f'out/parts/{nm}.webp', 'w': int(sx1-sx0), 'h': int(sy1-sy0)})
            parts.append([nm, int(bx0+sx0), int(by0+sy0), int(sx1-sx0), int(sy1-sy0), 1 if suffix == 'lo' else 2])
        poly = octagon_poly(upper, bx0, by0)
    else:
        crop = rgb.copy()
        a = Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
        crop.putalpha(a)
        key, nm = next_key(base_name)
        save_part(crop, nm)
        parts_manifest.append({'key': key, 'name': nm, 'file': f'out/parts/{nm}.webp', 'w': w, 'h': h})
        parts.append([nm, bx0, by0, w, h, 1])
        poly = None
    objects.append({'a': anchor, 'p': parts, 'o': poly, 'src': g['src'], 'clusters': g['clusters']})

# ---------- bridge parts ----------
bridge_info = {}
for name, b in bridges.items():
    mask = b['mask']
    ys, xs = np.where(mask)
    cx, cy = xs.mean(), ys.mean()
    pts = np.stack([xs-cx, ys-cy]).astype(np.float64)
    cov = np.cov(pts)
    evals, evecs = np.linalg.eigh(cov)
    axis = evecs[:, np.argmax(evals)]
    if axis[0] < 0: axis = -axis
    perp = np.array([-axis[1], axis[0]])
    if perp[1] < 0: perp = -perp
    t = pts.T @ perp       # cross coordinate, + = south side
    s = pts.T @ axis       # along coordinate
    T = np.percentile(np.abs(t), 99)
    S = np.percentile(np.abs(s), 99)
    deck = np.zeros((H, W), dtype=bool); deck[ys, xs] = (t >= -0.80*T) & (t <= 0.80*T)
    rback = np.zeros((H, W), dtype=bool); rback[ys, xs] = t < -0.38*T
    rfront = np.zeros((H, W), dtype=bool); rfront[ys, xs] = t > 0.38*T
    # under-arch shadow into deck: dark pixels near mask within bbox
    by0, by1, bx0, bx1 = ys.min(), ys.max(), xs.min(), xs.max()
    win = (slice(max(0,by0-6), min(H,by1+34)), slice(max(0,bx0-6), min(W,bx1+6)))
    dark = (arr[win].max(axis=2) < 130)
    near = ndimage.binary_dilation(mask[win], iterations=26)
    shad = dark & near & ~mask[win]
    deck[win] |= shad
    rgb = im.convert('RGBA')
    def part_sprite(sub, nm, alpha_val=255):
        ys2, xs2 = np.where(sub)
        if len(ys2) == 0: return None
        sx0, sx1, sy0, sy1 = xs2.min(), xs2.max()+1, ys2.min(), ys2.max()+1
        crop = rgb.crop((sx0, sy0, sx1, sy1))
        a = Image.fromarray((sub[sy0:sy1, sx0:sx1]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
        crop.putalpha(a)
        key, name2 = next_key(nm)
        save_part(crop, nm)
        parts_manifest.append({'key': key, 'name': nm, 'file': f'out/parts/{nm}.webp', 'w': int(sx1-sx0), 'h': int(sy1-sy0)})
        return [nm, int(sx0), int(sy0), int(sx1-sx0), int(sy1-sy0)], (int(sx0), int(sy0), int(sx1), int(sy1))
    dn = name.lower()
    deck_p, deck_bb = part_sprite(deck, f'bang1_{dn}_deck')
    rb_p, rb_bb = part_sprite(rback, f'bang1_{dn}_railb')
    rf_p, rf_bb = part_sprite(rfront, f'bang1_{dn}_railf')
    deck_top_y = deck_bb[1]
    objects.append({'a': [int(cx), int(deck_top_y)], 'p': [[deck_p[0], deck_p[1], deck_p[2], deck_p[3], deck_p[4], 0],
                                                            [rb_p[0], rb_p[1], rb_p[2], rb_p[3], rb_p[4], 1]], 'o': None, 'src': dn+'_A'})
    objects.append({'a': [int(cx), int(rf_bb[3])], 'p': [[rf_p[0], rf_p[1], rf_p[2], rf_p[3], rf_p[4], 1]], 'o': None, 'src': dn+'_B'})
    corridor_w = float(np.clip(0.66*2*T, 64, 92))
    bridge_info[name] = {'cx': float(cx), 'cy': float(cy), 'axis': [float(axis[0]), float(axis[1])],
                         'half_len': float(S+26), 'corridor_w': corridor_w, 'T': float(T), 'S': float(S),
                         'bbox': [int(bx0), int(by0), int(bx1), int(by1)]}
    footprints.append({'bridge': name, 'mask': mask})

json.dump({'parts': parts_manifest, 'objects': objects, 'bridges': bridge_info},
          open('out/objects.json', 'w'), indent=1)
print('objects:', len(objects), 'parts:', len(parts_manifest))
tot = sum(os.path.getsize(p['file']) for p in parts_manifest)
print('parts total bytes:', tot)
