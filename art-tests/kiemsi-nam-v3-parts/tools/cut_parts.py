"""Cut the two part sheets (Do, 2026-11-30) into clean separate PNGs: keep only solid pixels (drop the generation haze /
red-yellow fringe), 1 px soft edge, colours under the edge extended from the interior. Writes raw/<sheet>_<nn>.png,
catalog.json (bbox on sheet, size) and contact_<sheet>.jpg with ids."""
import sys, json, os, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
src = dict(a.split('=') for a in sys.argv[1:-1]); OUT = sys.argv[-1]; os.makedirs(OUT + '/raw', exist_ok=True)
import os.path
cat = json.load(open(OUT + '/catalog.json')) if os.path.exists(OUT + '/catalog.json') else {}
for sid, f in src.items():
    a = np.array(Image.open(f).convert('RGBA')); al = a[..., 3].astype(np.float32)
    core = al >= 200
    core = ndi.binary_opening(core, iterations=1)
    lab, n = ndi.label(ndi.binary_closing(core, iterations=2))
    sz = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
    keep = [i + 1 for i in range(n) if sz[i] >= 400]
    # order: rows top->bottom, then left->right
    sl = ndi.find_objects(lab)
    keep.sort(key=lambda i: (round(((sl[i - 1][0].start + sl[i - 1][0].stop) / 2) / 110), sl[i - 1][1].start))
    sheet = Image.fromarray(a).convert('RGBA'); bgc = Image.new('RGBA', sheet.size, (40, 44, 52, 255))
    dbg = bgc.copy(); d = ImageDraw.Draw(dbg)
    for k, i in enumerate(keep):
        ys, xs = sl[i - 1]; y0, y1, x0, x1 = max(0, ys.start - 3), min(a.shape[0], ys.stop + 3), max(0, xs.start - 3), min(a.shape[1], xs.stop + 3)
        m = ndi.binary_fill_holes(lab[y0:y1, x0:x1] == i)
        soft = np.clip(ndi.gaussian_filter(m.astype(np.float32), 0.7) * 1.15, 0, 1)
        alpha = np.maximum(m * 255.0, soft * 255).astype(np.uint8)
        rgb = a[y0:y1, x0:x1, :3].astype(np.float32)
        solid = m & (al[y0:y1, x0:x1] >= 230)
        if solid.sum() < 50: solid = m
        _, (iy, ix) = ndi.distance_transform_edt(~ndi.binary_erosion(solid, iterations=1), return_indices=True)
        rgb = np.where(ndi.binary_erosion(solid, iterations=1)[..., None], rgb, rgb[iy, ix])        # decontaminate the rim
        out = np.dstack([rgb, alpha]).astype(np.uint8); out[alpha == 0, :3] = 0
        pid = '%s_%02d' % (sid, k); Image.fromarray(out, 'RGBA').save('%s/raw/%s.png' % (OUT, pid))
        cat[pid] = dict(sheet=sid, bbox=[int(x0), int(y0), int(x1 - x0), int(y1 - y0)], px=int(m.sum()))
        dbg.alpha_composite(Image.fromarray(out, 'RGBA'), (int(x0), int(y0)))
        d.rectangle([x0, y0, x1, y1], outline=(255, 255, 0, 255)); d.text((x0 + 2, y0 + 1), '%02d' % k, fill=(255, 255, 0, 255))
    dbg.convert('RGB').save('%s/contact_%s.jpg' % (OUT, sid), quality=90)
    print(sid, len(keep))
json.dump(cat, open(OUT + '/catalog.json', 'w'), indent=1)
