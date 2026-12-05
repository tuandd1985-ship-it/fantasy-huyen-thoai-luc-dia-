import numpy as np, json, os
from PIL import Image, ImageDraw
from scipy import ndimage

SHEETS = {
 's1': '/home/hatch/workspace/user/files/60866A8A-C49A-4F91-9E96-A290292D799F-photo-91FF587F-1C71-4E86-9166-08E82D127BFC.jpg',
 's2': '/home/hatch/workspace/user/files/F5142D35-6779-4E09-8C36-4E5C1385EC18-photo-12D09B7A-C866-48C9-A8C7-F6D7109D3ECD.jpg',
}
os.makedirs('sheetprops', exist_ok=True)
allprops = []
for tag, path in SHEETS.items():
    im = Image.open(path).convert('RGB')
    arr = np.asarray(im).astype(np.float32) / 255.0
    mx = arr.max(axis=2); mn = arr.min(axis=2)
    S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    whiteish = (mn > 0.905) & (S < 0.11)
    # background = whiteish connected to border
    lab, n = ndimage.label(whiteish)
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    fg = ndimage.binary_closing(fg, iterations=1)
    fg = ndimage.binary_fill_holes(fg)
    lab2, n2 = ndimage.label(fg)
    sizes = ndimage.sum_labels(np.ones_like(lab2, dtype=np.float32), lab2, np.arange(1, n2+1))
    comps = []
    for l in range(1, n2+1):
        if sizes[l-1] < 350: continue
        ys, xs = np.where(lab2 == l)
        comps.append({'lab': l, 'bbox': [int(xs.min()), int(ys.min()), int(xs.max())+1, int(ys.max())+1], 'area': int(sizes[l-1])})
    # merge comps whose bboxes are within 12px
    parent = list(range(len(comps)))
    def find(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for i in range(len(comps)):
        for j in range(i+1, len(comps)):
            a, b = comps[i]['bbox'], comps[j]['bbox']
            if a[0]-12 < b[2] and b[0]-12 < a[2] and a[1]-12 < b[3] and b[1]-12 < a[3]:
                ri, rj = find(i), find(j)
                if ri != rj: parent[ri] = rj
    from collections import defaultdict
    groups = defaultdict(list)
    for i, c in enumerate(comps): groups[find(i)].append(c)
    print(tag, 'components:', len(comps), 'groups:', len(groups))
    for gi, (root, cs) in enumerate(sorted(groups.items(), key=lambda kv: (min(c['bbox'][1] for c in kv[1])//130, min(c['bbox'][0] for c in kv[1])))):
        labs = [c['lab'] for c in cs]
        mask = np.isin(lab2, labs)
        ys, xs = np.where(mask)
        bx0, bx1, by0, by1 = int(xs.min()), int(xs.max())+1, int(ys.min()), int(ys.max())+1
        m = mask[by0:by1, bx0:bx1]
        # soften alpha edge: erode 1px core + blur
        alpha = (m*255).astype(np.uint8)
        crop = im.crop((bx0, by0, bx1, by1)).convert('RGBA')
        crop.putalpha(Image.fromarray(alpha).filter(__import__('PIL.ImageFilter', fromlist=['GaussianBlur']).GaussianBlur(0.6)))
        name = f'{tag}_p{gi:02d}'
        crop.save(f'sheetprops/{name}.png')
        allprops.append({'name': name, 'sheet': tag, 'bbox': [bx0, by0, bx1, by1], 'w': bx1-bx0, 'h': by1-by0, 'area': int(mask.sum())})
json.dump(allprops, open('sheetprops_manifest.json', 'w'), indent=1)
print('total props:', len(allprops))
# QC sheet on dark bg with names
cols = 8; tw, th = 200, 170
rows = (len(allprops)+cols-1)//cols
sheet = Image.new('RGB', (cols*tw, rows*th), (38, 42, 50))
d = ImageDraw.Draw(sheet)
for i, p in enumerate(allprops):
    img = Image.open(f"sheetprops/{p['name']}.png")
    bgc = Image.new('RGBA', img.size, (70, 78, 90, 255)); bgc.alpha_composite(img)
    bgc.thumbnail((tw-8, th-24))
    x, y = (i%cols)*tw, (i//cols)*th
    sheet.paste(bgc.convert('RGB'), (x+4, y+20))
    d.text((x+6, y+5), f"{p['name']} {p['w']}x{p['h']}", fill=(255, 255, 0))
sheet.save('sheetprops_qc.png')
print('qc saved', sheet.size)
