import json, numpy as np, os
from PIL import Image, ImageFilter
from scipy import ndimage

im = Image.open('bang1_orig.png').convert('RGB')
lab = np.load('prop_labels.npy')
cluster_comps = {int(k): v for k, v in json.load(open('cluster_comps.json')).items()}
clusters = json.load(open('grid_clusters.json'))
man1 = json.load(open('props_manifest.json'))
REJECT = {3}  # frozen lake terrain chunk

os.makedirs('propsF', exist_ok=True)
final = []
def emit(mask, cls_ids, tag):
    ys, xs = np.where(mask)
    if len(ys) < 150: return
    bx0, bx1, by0, by1 = int(xs.min()), int(xs.max())+1, int(ys.min()), int(ys.max())+1
    m = mask[by0:by1, bx0:bx1]
    crop = im.crop((bx0, by0, bx1, by1)).convert('RGBA')
    alpha = Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    crop.putalpha(alpha)
    idx = len(final)
    fn = f"propsF/prop_{idx:02d}.png"
    crop.save(fn)
    old = sum(next(c['cells'] for c in clusters if c['id'] == cid) for cid in cls_ids)
    final.append({'idx': idx, 'file': fn, 'clusters': sorted(cls_ids), 'old_cells': old,
                  'bbox': [bx0, by0, bx1, by1], 'w': bx1-bx0, 'h': by1-by0,
                  'mask_area': int(mask.sum()), 'src': tag})

for g in man1:
    if g['idx'] in REJECT: continue
    compids = set()
    for cid in g['clusters']: compids |= set(cluster_comps.get(cid, []))
    mask = np.isin(lab, list(compids)) if compids else None
    if mask is None: continue
    bx0, by0, bx1, by1 = g['bbox']
    sub = mask[by0:by1, bx0:bx1]
    fill = sub.mean()
    need_split = fill < 0.30 or g['w'] > 300 or g['h'] > 300
    if need_split:
        opened = ndimage.binary_opening(sub, structure=np.ones((3, 3)))
        olab, on = ndimage.label(opened)
        pieces = []
        for i in range(1, on+1):
            pm = olab == i
            if pm.sum() < 800: continue
            grown = ndimage.binary_dilation(pm, iterations=3) & sub
            pieces.append(grown)
        # keep only pieces whose center is >50px from others; leftover pixels join nearest piece
        if len(pieces) >= 2:
            covered = np.zeros_like(sub)
            for p in pieces: covered |= p
            rest = sub & ~covered
            if rest.any():
                # assign rest pixels to nearest piece by distance transform of complement
                _, inds = ndimage.distance_transform_edt(~covered, return_indices=True)
                nearest = np.zeros(sub.shape, dtype=int)
                # label covered pieces
                clab, cn = ndimage.label(covered)
                nearest = clab[tuple(inds)] if False else None
                # simpler: for each piece, dilate iteratively to absorb nearby rest
                for _ in range(30):
                    if not rest.any(): break
                    for pi in range(len(pieces)):
                        grow = ndimage.binary_dilation(pieces[pi], iterations=1) & sub
                        newp = grow & ~covered
                        if newp.any():
                            pieces[pi] |= newp; covered |= newp
                    rest = sub & ~covered
            for p in pieces:
                full = np.zeros_like(mask); full[by0:by1, bx0:bx1] = p
                emit(full, g['clusters'], f"split{g['idx']}")
            continue
    emit(mask, g['clusters'], f"g{g['idx']}")

json.dump(final, open('propsF_manifest.json', 'w'), indent=1)
print("final props:", len(final))
for m in final: print(m['idx'], m['src'], 'cl', m['clusters'], f"{m['w']}x{m['h']}", 'cells', m['old_cells'], 'bbox', m['bbox'])
