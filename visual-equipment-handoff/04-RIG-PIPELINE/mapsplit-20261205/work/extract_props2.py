import json, numpy as np, os
from PIL import Image, ImageFilter
from scipy import ndimage

im = Image.open('bang1_orig.png').convert('RGB')
arr = np.asarray(im).astype(np.float32) / 255.0
R, G, B = arr[..., 0], arr[..., 1], arr[..., 2]
lab = np.load('prop_labels.npy')
ncomp = lab.max()
sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.float32), lab, np.arange(1, ncomp+1))
clusters = json.load(open('grid_clusters.json'))
CW, CH = 2804/100, 2244/80

water = (B > R + 0.08) & (G > R + 0.05) & (B > 0.35)

# components touching each small cluster
comp_clusters = {}
for c in clusters:
    if c['id'] == 1 or c['cells'] > 60: continue
    for gy in range(c['cy0'], c['cy1']+1):
        for gx in range(c['cx0'], c['cx1']+1):
            for fx, fy in ((0.5,0.5),(0.2,0.2),(0.8,0.8),(0.2,0.8),(0.8,0.2)):
                px = min(2803, int((gx+fx)*CW)); py = min(2243, int((gy+fy)*CH))
                l = int(lab[py, px])
                if l and 150 <= sizes[l-1] <= 160000:
                    comp_clusters.setdefault(l, set()).add(c['id'])
cand = sorted(comp_clusters)
print("candidate components:", len(cand))
bboxes = {}
for l in cand:
    ys, xs = np.where(lab == l)
    bboxes[l] = (xs.min(), ys.min(), xs.max()+1, ys.max()+1)
# merge components whose dilated bboxes overlap and union stays <= 360px
parent = {l: l for l in cand}
def find(a):
    while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
    return a
for i, a in enumerate(cand):
    for b in cand[i+1:]:
        ax0, ay0, ax1, ay1 = bboxes[a]; bx0, by0, bx1, by1 = bboxes[b]
        if ax0-12 < bx1 and bx0-12 < ax1 and ay0-12 < by1 and by0-12 < ay1:
            ux, uy = max(ax1,bx1)-min(ax0,bx0), max(ay1,by1)-min(ay0,by0)
            if ux <= 360 and uy <= 360:
                ra, rb = find(a), find(b)
                if ra != rb: parent[ra] = rb
from collections import defaultdict
groups = defaultdict(list)
for l in cand: groups[find(l)].append(l)
print("props after tight merge:", len(groups))

os.makedirs('props2', exist_ok=True)
manifest = []
for gi, (root, comps) in enumerate(sorted(groups.items(), key=lambda kv: min(bboxes[l][1] for l in kv[1]))):
    mask = np.isin(lab, comps)
    ys, xs = np.where(mask)
    bx0, bx1, by0, by1 = int(xs.min()), int(xs.max())+1, int(ys.min()), int(ys.max())+1
    m = mask[by0:by1, bx0:bx1]
    wfrac = float(water[by0:by1, bx0:bx1][m].mean()) if m.any() else 0
    fill = float(m.mean())
    crop = im.crop((bx0, by0, bx1, by1)).convert('RGBA')
    alpha = Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    crop.putalpha(alpha)
    fn = f"props2/prop_{gi:02d}.png"
    crop.save(fn)
    cls = sorted({cid for l in comps for cid in comp_clusters[l]})
    old_cells = sum(next(c['cells'] for c in clusters if c['id'] == cid) for cid in cls)
    manifest.append({'idx': gi, 'file': fn, 'clusters': cls, 'old_cells': old_cells, 'comps': comps,
                     'bbox': [bx0, by0, bx1, by1], 'w': bx1-bx0, 'h': by1-by0,
                     'mask_area': int(mask.sum()), 'water_frac': round(wfrac, 3), 'fill': round(fill, 3)})
json.dump(manifest, open('props2_manifest.json', 'w'), indent=1)
print("saved", len(manifest))
for m in manifest: print(m['idx'], 'cl', m['clusters'], f"{m['w']}x{m['h']}", 'cells', m['old_cells'], 'water', m['water_frac'], 'fill', m['fill'], 'bbox', m['bbox'])
