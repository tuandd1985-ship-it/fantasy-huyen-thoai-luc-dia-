import numpy as np, json, sys
from PIL import Image, ImageDraw
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'; OUT = REPO + '/art-tests/maps/lang-layers-v1'
orig = Image.open(REPO + '/art-tests/maps-desktop-v2/game/lang_khoi_dau_2800.webp').convert('RGB')
old = np.load('grid_old.npy'); new = np.load('grid_new.npy')
def grid_img(g, col):
    im = orig.copy().convert('RGBA'); lay = Image.new('RGBA', im.size); d = ImageDraw.Draw(lay)
    for r in range(100):
        for c in range(100):
            if g[r, c]: d.rectangle([c * 28, r * 28, c * 28 + 27, r * 28 + 27], fill=col)
    im.alpha_composite(lay); return im.convert('RGB')
a = grid_img(old, (255, 0, 0, 100)).resize((1100, 1100)); b = grid_img(new, (255, 0, 0, 100)).resize((1100, 1100))
sheet = Image.new('RGB', (2230, 1150), (24, 24, 28)); d = ImageDraw.Draw(sheet)
sheet.paste(a, (10, 40)); sheet.paste(b, (1120, 40))
d.text((14, 12), 'Luoi cu: chan ca tan cay, mai nha, la co (%.1f%% o bi chan)' % (100 * old.mean()), fill=(255, 255, 255))
d.text((1124, 12), 'Luoi moi: chi chan goc cay, chan tuong, chan da, nuoc, vach (%.1f%%)' % (100 * new.mean()), fill=(255, 255, 255))
sheet.save(OUT + '/collision_before_after.jpg', quality=88)
# hero scenes: ground + Y-sorted sprites with hero inserted by feet Y; fade overlapping sprites in front of hero
lay = json.load(open(OUT + '/layers.json', encoding='utf-8'))
ground = Image.open(OUT + '/' + lay['ground']).convert('RGBA')
hero = Image.open(REPO + '/art-tests/hero-edge-clean/cleaned_png/hero-swordsman-male.png').convert('RGBA'); hero = hero.crop(hero.getbbox())
hh = 96; hero = hero.resize((round(hero.width * hh / hero.height), hh), Image.LANCZOS)
cache = {}
def spr(L):
    if L['file'] not in cache: cache[L['file']] = Image.open(OUT + '/' + L['file']).convert('RGBA')
    return cache[L['file']]
def scene(feet, box, fade):
    x0, y0, x1, y1 = box
    c = ground.crop(box).copy()
    hb = (feet[0] - hero.width // 2, feet[1] - hh, feet[0] + hero.width // 2, feet[1])
    drawn = False
    for L in lay['objects']:
        if L['x'] > x1 or L['y'] > y1 or L['x'] + L['w'] < x0 or L['y'] + L['h'] < y0: continue
        if not drawn and L['baseY'] > feet[1]:
            c.alpha_composite(hero, (hb[0] - x0, hb[1] - y0)); drawn = True
        im = spr(L)
        over = L['baseY'] > feet[1] and not (L['x'] > hb[2] or L['x'] + L['w'] < hb[0] or L['y'] > hb[3] or L['y'] + L['h'] < hb[1])
        if fade and over:
            a = np.array(im); a[..., 3] = (a[..., 3] * 0.35).astype(np.uint8); im = Image.fromarray(a)
        c.alpha_composite(im, (L['x'] - x0, L['y'] - y0))
    if not drawn: c.alpha_composite(hero, (hb[0] - x0, hb[1] - y0))
    return c.convert('RGB')
spots = [((1140, 1720), 'sau tan cay'), ((615, 545), 'sau mai nha'), ((1268, 1388), 'sau la co quang truong')]
spots = [tuple(map(int, a.split(','))) for a in sys.argv[1:]] and [((int(a.split(',')[0]), int(a.split(',')[1])), a) for a in sys.argv[1:]] or spots
pw = 420; rows = []
for (fx, fy), name in spots:
    box = (fx - pw // 2, fy - 260, fx + pw // 2, fy + 120)
    rows.append((orig.crop(box), scene((fx, fy), box, False), scene((fx, fy), box, True), name))
sh = Image.new('RGB', (pw * 3 + 40, len(rows) * (380 + 34) + 10), (24, 24, 28)); d = ImageDraw.Draw(sh)
for i, (a, b, c, name) in enumerate(rows):
    Y = 10 + i * 414
    for j, (im, t) in enumerate(((a, 'goc'), (b, 'hero ' + name + ', 100%'), (c, 'mo 35%'))):
        sh.paste(im, (10 + j * (pw + 10), Y + 24)); d.text((14 + j * (pw + 10), Y + 6), t, fill=(240, 240, 240))
sh.save(OUT + '/comparison.jpg', quality=90)
