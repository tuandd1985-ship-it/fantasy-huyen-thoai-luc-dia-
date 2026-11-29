"""Reference renderer + review images for a built map: composite, preview.jpg (map + hero under canopy fade), collision_debug.jpg."""
import json, sys, numpy as np
from PIL import Image, ImageDraw
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'
mid = sys.argv[1]; OUT = REPO + '/art-tests/maps/%s-v1' % mid
M = json.load(open(OUT + '/objects.json', encoding='utf-8')); W, H = M['world']
ground = Image.open(REPO + '/' + M['ground']).convert('RGBA')
CACHE = {}
def img(f, w, h):
    k = (f, w, h)
    if k not in CACHE: CACHE[k] = Image.open(REPO + '/' + f).convert('RGBA').resize((w, h), Image.LANCZOS)
    return CACHE[k]
hero = Image.open(REPO + '/art-tests/hero-edge-clean/cleaned_png/hero-swordsman-male.png').convert('RGBA'); hero = hero.crop(hero.getbbox())
HH = 135; hero = hero.resize((round(hero.width * HH / hero.height), HH), Image.LANCZOS)
def inside(pt, poly):
    x, y = pt; c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def render(chars=(), box=None, fade=True):
    c = ground.copy()
    for o in M['objects']:
        for p in o['parts']:
            if p['layer'] == 'ground': c.alpha_composite(img(p['file'], p['w'], p['h']), (p['x'], p['y']))
    for o in M['objects']:
        for p in o['parts']:
            if p['layer'] == 'shadow': c.alpha_composite(img(p['file'], p['w'], p['h']), (p['x'], p['y']))
    items = []
    for o in M['objects']:
        if o['asset'] == 'wood_bridge':
            for p in o['parts']:
                if p['layer'] == 'entity': items.append((p['sortY'], 0, dict(o, parts=[p], anchor=[o['anchor'][0], p['sortY']])))
        else: items.append((o['anchor'][1], 0, o))
    items += [(ch[1], 1, ch) for ch in chars]
    items.sort(key=lambda t: (t[0], t[1]))
    for _, kind, it in items:
        if kind == 1: c.alpha_composite(hero, (int(it[0] - hero.width / 2), int(it[1] - HH))); continue
        for p in it['parts']:
            if p['layer'] in ('shadow', 'ground'): continue
            im = img(p['file'], p['w'], p['h'])
            if fade and p['fade'] and any(ch[1] < it['anchor'][1] and any(inside((ch[0], ch[1] - HH * 0.4), pl) for pl in it['occlusion']) for ch in chars):
                a = np.array(im); a[..., 3] = (a[..., 3] * p['fade']).astype(np.uint8); im = Image.fromarray(a)
            c.alpha_composite(im, (p['x'], p['y']))
    c = c.convert('RGB'); return c.crop(box) if box else c
full = render(); full.save(OUT + '/composite_%dx%d.jpg' % (W, H), quality=88)
SW = 1400; SH = round(SW * H / W)
C = json.load(open(OUT + '/collision.json', encoding='utf-8')); CELL = C['cell_px']
dbg = full.convert('RGBA'); ov = Image.new('RGBA', dbg.size); d = ImageDraw.Draw(ov)
for r, row in enumerate(C['grid_rle']):
    for part in (row.split(',') if row else []):
        a, _, b = part.partition('-')
        for cc in range(int(a), int(b or a) + 1): d.rectangle([cc * CELL, r * CELL, cc * CELL + CELL - 1, r * CELL + CELL - 1], fill=(255, 0, 0, 80))
for o in M['objects']:
    for pl in o['collision']: d.polygon([tuple(v) for v in pl], outline=(255, 230, 0, 255))
z = M['zones']; s = z['safe']
d.ellipse([s['x'] - s['r'], s['y'] - s['r'], s['x'] + s['r'], s['y'] + s['r']], outline=(60, 255, 60, 255), width=8)
d.text((s['x'] - 40, s['y'] - 10), 'SAFE', fill=(60, 255, 60, 255))
for p in z['portals']:
    col = (0, 220, 255, 255) if p['active'] else (180, 180, 180, 255)
    d.ellipse([p['x'] - 40, p['y'] - 40, p['x'] + 40, p['y'] + 40], outline=col, width=10)
    n = p['no_spawn']; d.ellipse([n['x'] - n['r'], n['y'] - n['r'], n['x'] + n['r'], n['y'] + n['r']], outline=(255, 140, 0, 255), width=6)
dbg.alpha_composite(ov); dbg = dbg.convert('RGB').resize((SW, SH), Image.LANCZOS); dd = ImageDraw.Draw(dbg)
for p in z['portals']:
    x, y = p['x'] * SW / W, p['y'] * SH / H
    t = '%s -> %s' % (p['exit_id'], p['to'] or 'du tru'); tx = min(max(4, x - 40), SW - 150); ty = min(max(4, y + 18), SH - 16)
    dd.rectangle([tx - 2, ty - 2, tx + 8 * len(t), ty + 12], fill=(0, 0, 0)); dd.text((tx, ty), t, fill=(255, 255, 255))
dbg.save(OUT + '/collision_debug.jpg', quality=88)
trees = [o for o in M['objects'] if o['asset'].startswith('tree') and 500 < o['anchor'][1] < H - 300 and 400 < o['anchor'][0] < W - 400]
trees.sort(key=lambda o: abs(o['anchor'][0] - W / 2) + abs(o['anchor'][1] - H / 2))
sheet = Image.new('RGB', (SW + 30, SH + 45 + 283 + 15), (22, 22, 26)); dr = ImageDraw.Draw(sheet)
sheet.paste(full.resize((SW, SH), Image.LANCZOS), (15, 15))
shots = []
for t in trees[:2]:
    hx, hy = t['anchor'][0] + 10, t['anchor'][1] - 55; box = (hx - 300, hy - 330, hx + 300, hy + 170)
    shots += [(render([(hx, hy)], box, False), '%s: hero sau tan' % t['asset']), (render([(hx, hy)], box, True), 'tan mo 0.35')]
for i, (im, t) in enumerate(shots[:4]):
    x = 15 + i * 352; sheet.paste(im.resize((340, 283), Image.LANCZOS), (x, SH + 45)); dr.text((x + 4, SH + 28), t, fill=(240, 240, 240))
sheet.save(OUT + '/preview.jpg', quality=90)
print('preview ok', mid)
