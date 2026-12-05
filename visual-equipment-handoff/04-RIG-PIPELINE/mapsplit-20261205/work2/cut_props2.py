import numpy as np, json, os
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

SHEETS = {
 's1': '/home/hatch/workspace/user/files/60866A8A-C49A-4F91-9E96-A290292D799F-photo-91FF587F-1C71-4E86-9166-08E82D127BFC.jpg',
 's2': '/home/hatch/workspace/user/files/F5142D35-6779-4E09-8C36-4E5C1385EC18-photo-12D09B7A-C866-48C9-A8C7-F6D7109D3ECD.jpg',
}
os.makedirs('sheetprops2', exist_ok=True)
allprops = []
for tag, path in SHEETS.items():
    im = Image.open(path).convert('RGB')
    arr = np.asarray(im).astype(np.float32) / 255.0
    mx = arr.max(axis=2); mn = arr.min(axis=2)
    S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    whiteish = (mn > 0.905) & (S < 0.11)
    lab, n = ndimage.label(whiteish)
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))) - {0}
    fg = ~np.isin(lab, list(border))
    fg = ndimage.binary_closing(fg, iterations=1)
    fg = ndimage.binary_fill_holes(fg)
    lab2, n2 = ndimage.label(fg)
    sizes = ndimage.sum_labels(np.ones_like(lab2, dtype=np.float32), lab2, np.arange(1, n2+1))
    big = [l for l in range(1, n2+1) if sizes[l-1] >= 350]
    cents = {}
    for l in big:
        ys, xs = np.where(lab2 == l); cents[l] = (xs.mean(), ys.mean())
    # attach small comps to nearest big within 45px (centroid distance)
    assign = {l: l for l in big}
    for l in range(1, n2+1):
        if sizes[l-1] >= 350: continue
        ys, xs = np.where(lab2 == l)
        if len(ys) == 0: continue
        cx, cy = xs.mean(), ys.mean()
        best, bd = None, 45
        for bl, (bx, by) in cents.items():
            d = ((cx-bx)**2 + (cy-by)**2) ** 0.5
            if d < bd: bd, best = d, bl
        if best: assign[l] = best
    groups = {}
    for l, g in assign.items(): groups.setdefault(g, []).append(l)
    props = []
    for g, labs in groups.items():
        mask = np.isin(lab2, labs)
        ys, xs = np.where(mask)
        props.append((int(ys.min())//130, int(xs.min()), mask, [int(xs.min()), int(ys.min()), int(xs.max())+1, int(ys.max())+1]))
    props.sort()
    for gi, (_, _, mask, bb) in enumerate(props):
        bx0, by0, bx1, by1 = bb
        m = mask[by0:by1, bx0:bx1]
        crop = im.crop((bx0, by0, bx1, by1)).convert('RGBA')
        crop.putalpha(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)))
        name = f'{tag}_q{gi:02d}'
        crop.save(f'sheetprops2/{name}.png')
        allprops.append({'name': name, 'sheet': tag, 'bbox': bb, 'w': bx1-bx0, 'h': by1-by0, 'area': int(mask.sum())})
    print(tag, 'props:', len(props))
json.dump(allprops, open('sheetprops2_manifest.json', 'w'), indent=1)
cols = 8; tw, th = 200, 170
rows = (len(allprops)+cols-1)//cols
sheet = Image.new('RGB', (cols*tw, rows*th), (38, 42, 50))
d = ImageDraw.Draw(sheet)
for i, p in enumerate(allprops):
    img = Image.open(f"sheetprops2/{p['name']}.png")
    bgc = Image.new('RGBA', img.size, (70, 78, 90, 255)); bgc.alpha_composite(img)
    bgc.thumbnail((tw-8, th-24))
    x, y = (i%cols)*tw, (i//cols)*th
    sheet.paste(bgc.convert('RGB'), (x+4, y+20))
    d.text((x+6, y+5), f"{p['name']} {p['w']}x{p['h']}", fill=(255, 255, 0))
sheet.save('sheetprops2_qc.png')
print('total:', len(allprops), 'qc:', sheet.size)
