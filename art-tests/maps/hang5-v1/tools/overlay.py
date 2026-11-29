import json, sys
from PIL import Image, ImageDraw
img, lay, out = sys.argv[1:4]
L = json.load(open(lay, encoding='utf-8'))
im = Image.open(img).convert('RGB').resize((1536, 1024)); im = im.resize((3072, 2048)); d = ImageDraw.Draw(im)
S = 2
for p in L['platforms']:
    col = (255, 230, 0) if p['kind'] == 'ledge' else (0, 255, 120)
    d.line([(x * S, y * S) for x, y in p['pts']], fill=col, width=7)
    x, y = p['pts'][0]; d.text((x * S + 6, y * S - 22), p['id'], fill=col)
for l in L['ladders']:
    d.rectangle([(l['x'] - 14) * S, l['top'] * S, (l['x'] + 14) * S, l['bottom'] * S], outline=(0, 200, 255), width=6)
for dd in L['doors']:
    d.rectangle([(dd['x'] - dd['w'] / 2) * S, (dd['y'] - dd['h']) * S, (dd['x'] + dd['w'] / 2) * S, dd['y'] * S], outline=(255, 60, 255), width=7)
for h in L.get('hazards', []):
    d.rectangle([h['x0'] * S, h['y0'] * S, h['x1'] * S, h['y1'] * S], outline=(255, 0, 0), width=7)
im.resize((1536, 1024)).save(out, quality=88)
