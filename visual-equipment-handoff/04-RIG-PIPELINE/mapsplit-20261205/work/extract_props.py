import json, numpy as np, os
from PIL import Image, ImageFilter
from scipy import ndimage

im = Image.open('bang1_orig.png').convert('RGB')
arr = np.asarray(im).astype(np.float32) / 255.0
mx = arr.max(axis=2); mn = arr.min(axis=2)
S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
V = mx
nonsnow = ~((V > 0.72) & (S < 0.30))
lab, ncomp = ndimage.label(nonsnow)
print("image components:", ncomp)
sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, ncomp+1))

bmp = np.array(json.load(open('map4_grid.json')))
labels = np.load('grid_labels.npy')
clusters = json.load(open('grid_clusters.json'))
CW, CH = 2804/100, 2244/80

# component ids touching each small cluster's cells (sampled at cell centers + corners)
from collections import defaultdict
cluster_comps = {}
for c in clusters:
    if c['id'] == 1 or c['cells'] > 60: continue
    ids = set()
    for gy in range(c['cy0'], c['cy1']+1):
        for gx in range(c['cx0'], c['cx1']+1):
            for fx, fy in ((0.5,0.5),(0.2,0.2),(0.8,0.8),(0.2,0.8),(0.8,0.2)):
                px = min(2803, int((gx+fx)*CW)); py = min(2243, int((gy+fy)*CH))
                l = lab[py, px]
                if l: ids.add(int(l))
    # drop giant terrain comps (>200k px)
    ids = {i for i in ids if sizes[i-1] < 200000}
    if ids: cluster_comps[c['id']] = ids

# union-find over clusters sharing a component
parent = {cid: cid for cid in cluster_comps}
def find(a):
    while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
    return a
comp_owner = {}
for cid, ids in cluster_comps.items():
    for i in ids:
        if i in comp_owner:
            ra, rb = find(cid), find(comp_owner[i])
            if ra != rb: parent[ra] = rb
        else: comp_owner[i] = cid
groups = defaultdict(list)
for cid in cluster_comps: groups[find(cid)].append(cid)
print("prop groups:", len(groups))

os.makedirs('props', exist_ok=True)
manifest = []
gi = 0
for root, cids in sorted(groups.items()):
    compids = set()
    for cid in cids: compids |= cluster_comps[cid]
    mask = np.isin(lab, list(compids))
    ys, xs = np.where(mask)
    bx0, bx1, by0, by1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
    m = mask[by0:by1, bx0:bx1]
    crop = im.crop((bx0, by0, bx1, by1)).convert('RGBA')
    alpha = Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    crop.putalpha(alpha)
    fn = f"props/prop_{gi:02d}.png"
    crop.save(fn)
    old_cells = sum(next(c['cells'] for c in clusters if c['id'] == cid) for cid in cids)
    manifest.append({'idx': gi, 'file': fn, 'clusters': cids, 'old_cells': old_cells,
                     'bbox': [int(bx0), int(by0), int(bx1), int(by1)], 'w': int(bx1-bx0), 'h': int(by1-by0),
                     'mask_area': int(mask.sum())})
    gi += 1
json.dump(manifest, open('props_manifest.json', 'w'), indent=1)
np.save('prop_labels.npy', lab)
json.dump({str(k): sorted(v) for k, v in cluster_comps.items()}, open('cluster_comps.json', 'w'))
print("saved", len(manifest), "props")
for m in manifest: print(m['idx'], 'clusters', m['clusters'], m['w'], 'x', m['h'], 'old_cells', m['old_cells'], 'bbox', m['bbox'])
