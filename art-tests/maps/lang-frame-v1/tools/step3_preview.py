"""Render previews from objects.json exactly as the engine rule describes (reference renderer for Muse/Luna)."""
import json, sys, numpy as np
from PIL import Image, ImageDraw
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'; OUT = REPO + '/art-tests/maps/lang-frame-v1'
M = json.load(open(OUT + '/objects.json', encoding='utf-8')); W, H = M['world']
ground = Image.open(REPO + '/' + M['ground']).convert('RGBA')
C = {}
def img(f, w, h):
    k = (f, w, h)
    if k not in C: C[k] = Image.open(REPO + '/' + f).convert('RGBA').resize((w, h), Image.LANCZOS)
    return C[k]
hero = Image.open(REPO + '/art-tests/hero-edge-clean/cleaned_png/hero-swordsman-male.png').convert('RGBA'); hero = hero.crop(hero.getbbox())
HH = 105; hero = hero.resize((round(hero.width * HH / hero.height), HH), Image.LANCZOS)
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
            if p['layer'] == 'shadow': c.alpha_composite(img(p['file'], p['w'], p['h']), (p['x'], p['y']))
    items = []
    for o in M['objects']:
        items.append((o['anchor'][1], 0, o))
    for ch in chars: items.append((ch[1], 1, ch))
    items.sort(key=lambda t: (t[0], t[1]))
    for _, kind, it in items:
        if kind == 1:
            c.alpha_composite(hero, (int(it[0] - hero.width / 2), int(it[1] - HH))); continue
        o = it
        for p in o['parts']:
            if p['layer'] == 'shadow': continue
            im = img(p['file'], p['w'], p['h'])
            if fade and p['fade'] and any(ch[1] < o['anchor'][1] and any(inside((ch[0], ch[1] - HH * 0.4), pl) for pl in o['occlusion']) for ch in chars):
                a = np.array(im); a[..., 3] = (a[..., 3] * p['fade']).astype(np.uint8); im = Image.fromarray(a)
            c.alpha_composite(im, (p['x'], p['y']))
    c = c.convert('RGB')
    return c.crop(box) if box else c
full = render()
full.save(OUT + '/composite_3640x2436.jpg', quality=90)
# collision overlay
grid_rle = json.load(open(OUT + '/collision.json', encoding='utf-8'))['grid_rle']; CELL = 28
dbg = full.convert('RGBA'); ov = Image.new('RGBA', dbg.size); d = ImageDraw.Draw(ov)
for r, row in enumerate(grid_rle):
    for part in (row.split(',') if row else []):
        a, _, b = part.partition('-')
        for cc in range(int(a), int(b or a) + 1): d.rectangle([cc * CELL, r * CELL, cc * CELL + CELL - 1, r * CELL + CELL - 1], fill=(255, 0, 0, 80))
for o in M['objects']:
    for pl in o['collision']: d.polygon([tuple(v) for v in pl], outline=(255, 230, 0, 255))
z = M['zones']
for (x, y), col, t in [(z['start'], (60, 255, 60), 'start'), ([z['portal_south_gate']['x'], z['portal_south_gate']['y']], (0, 220, 255), 'portal')] + [(p, (255, 200, 0), 'npc') for p in z['npc']]:
    d.ellipse([x - 18, y - 18, x + 18, y + 18], outline=col + (255,), width=4); d.text((x + 22, y - 8), t, fill=col + (255,))
s = z['safe']; d.ellipse([s['x'] - s['r'], s['y'] - s['r'], s['x'] + s['r'], s['y'] + s['r']], outline=(60, 255, 60, 200), width=3)
dbg.alpha_composite(ov); dbg.convert('RGB').resize((1400, 937), Image.LANCZOS).save(OUT + '/collision_debug.jpg', quality=88)
# hero tests
tree = sorted([o for o in M['objects'] if o['asset'] == 'tree_oak' and 700 < o['anchor'][1] < H - 400 and 500 < o['anchor'][0] < W - 500], key=lambda o: abs(o['anchor'][0] - 1900))[0]
house = [o for o in M['objects'] if o['id'] == 'house_P2'][0]
def shot(o, dy):
    hx, hy = o['anchor'][0] + 10, o['anchor'][1] - dy
    box = (hx - 300, hy - 330, hx + 300, hy + 170)
    return render([(hx, hy)], box, False), render([(hx, hy)], box, True)
t1, t2 = shot(tree, 60); h1, h2 = shot(house, int(house['display'][1] * 0.42))
sheet = Image.new('RGB', (1400 + 30, 937 + 45 + 283 + 15), (22, 22, 26)); dr = ImageDraw.Draw(sheet)
sheet.paste(full.resize((1400, 937), Image.LANCZOS), (15, 15))
for i, (im, t) in enumerate([(t1, 'hero sau tan cay (khong mo)'), (t2, 'tan mo 0.35'), (h1, 'hero sau mai nha (khong mo)'), (h2, 'mai mo 0.35')]):
    x = 15 + i * 352; sheet.paste(im.resize((340, 283), Image.LANCZOS), (x, 937 + 45)); dr.text((x + 4, 937 + 28), t, fill=(240, 240, 240))
sheet.save(OUT + '/preview.jpg', quality=90)
for n, im in (('hero_under_canopy.jpg', Image.fromarray(np.hstack([np.array(t1), np.array(t2)]))), ('hero_behind_roof.jpg', Image.fromarray(np.hstack([np.array(h1), np.array(h2)])))):
    im.save(OUT + '/' + n, quality=90)
print('tree', tree['id'], tree['anchor'], 'house', house['anchor'])
