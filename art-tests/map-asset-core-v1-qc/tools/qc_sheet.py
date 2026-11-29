import json, os, glob, numpy as np
from PIL import Image, ImageDraw
R = r'C:/Users/Do Tuan/Desktop/fantasy-game/art-tests/map-asset-core-v1'; os.chdir(R)
OUT = r'C:/Users/DOTUAN~1/AppData/Local/Temp/claude/29d8c2cc925c7ca1/a49993f6-247e-48ac-a49f-eb3a1e4af3ba/scratchpad/'
BG = (120, 150, 90, 255)
def tile(d, kind):
    md = json.load(open(d + '/metadata.json')); W, H = md['sizePx']
    if kind == 'house': base, top = 'body', 'roof'
    else: base, top = 'trunk', 'canopy'
    imgs = {k: Image.open('%s/%s.png' % (d, k)).convert('RGBA') for k in (base, top)}
    sh = Image.open(d + '/shadow.png').convert('RGBA') if kind == 'tree' else None
    panels = []
    for mode in ('full', 'fade', 'base_only', 'top_only'):
        c = Image.new('RGBA', (W, H), BG)
        if sh: c.alpha_composite(sh)
        if mode != 'top_only': c.alpha_composite(imgs[base])
        if mode in ('full', 'fade', 'top_only'):
            t = imgs[top]
            if mode == 'fade':
                a = np.array(t); a[..., 3] = (a[..., 3] * 0.35).astype(np.uint8); t = Image.fromarray(a)
            c.alpha_composite(t)
        dr = ImageDraw.Draw(c)
        if mode == 'full':
            for p in md['collision']['polygons']: dr.polygon([tuple(v) for v in p], outline=(255, 0, 0, 255))
            for p in md['occlusion']['polygons']: dr.polygon([tuple(v) for v in p], outline=(0, 120, 255, 255))
            ax, ay = md['anchorPx']; dr.line([(ax - 12, ay), (ax + 12, ay)], fill=(255, 255, 0, 255), width=2); dr.line([(ax, ay - 12), (ax, ay + 12)], fill=(255, 255, 0, 255), width=2)
        dr.text((6, 6), '%s %s' % (os.path.basename(d), mode), fill=(255, 255, 255, 255))
        panels.append(c.convert('RGB'))
    s = Image.new('RGB', (W * 4 + 30, H), (20, 20, 24))
    for i, p in enumerate(panels): s.paste(p, (i * (W + 10), 0))
    return s
rows = [tile(d, 'house') for d in sorted(glob.glob('buildings/*'))]
sheet = Image.new('RGB', (rows[0].width, sum(r.height + 10 for r in rows)), (20, 20, 24)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 10
sheet.resize((sheet.width // 2, sheet.height // 2)).save(OUT + 'qc_houses.jpg', quality=90)
rows = [tile(d, 'tree') for d in sorted(glob.glob('vegetation/*'))]
sheet = Image.new('RGB', (rows[0].width, sum(r.height + 10 for r in rows)), (20, 20, 24)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height + 10
sheet.resize((sheet.width // 2, sheet.height // 2)).save(OUT + 'qc_trees.jpg', quality=90)
# rocks + bridge + chest with collision
ps = []
for d in sorted(glob.glob('rocks/*')) + ['water/wood_bridge', 'decorations/dig_chest']:
    md = json.load(open(d + '/metadata.json')); W, H = md['sizePx']
    c = Image.new('RGBA', (W, H), BG)
    if d.endswith('bridge'):
        for k in ('deck', 'rail_back', 'rail_front'): c.alpha_composite(Image.open('%s/%s.png' % (d, k)).convert('RGBA'))
    elif d.endswith('chest'): c.alpha_composite(Image.open(d + '/closed-reference.png').convert('RGBA'))
    else: c.alpha_composite(Image.open(d + '/sprite.png').convert('RGBA'))
    dr = ImageDraw.Draw(c)
    for p in md.get('collision', {}).get('polygons', []): dr.polygon([tuple(v) for v in p], outline=(255, 0, 0, 255))
    for p in (md.get('walkable') or {}).get('polygons', []): dr.polygon([tuple(v) for v in p], outline=(0, 255, 0, 255))
    ax, ay = md['anchorPx']; dr.line([(ax - 10, ay), (ax + 10, ay)], fill=(255, 255, 0, 255), width=2)
    ps.append(c.convert('RGB'))
s = Image.new('RGB', (sum(p.width + 10 for p in ps), 512), (20, 20, 24)); x = 0
for p in ps: s.paste(p, (x, 0)); x += p.width + 10
s.save(OUT + 'qc_rocks_bridge.jpg', quality=90)
