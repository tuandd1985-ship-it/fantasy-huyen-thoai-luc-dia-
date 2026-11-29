"""Rest-pose test assemblies from the cut parts (sheet coords, centre-x / top-y placement), scaled into the 768x640 cell
with feet on y 620. Purpose: check proportions and how long the legs are vs the current chibi rig before rigging."""
import json, sys
from PIL import Image, ImageDraw
D = sys.argv[1]; cat = json.load(open(D + '/catalog.json'))
def P(pid): return Image.open('%s/raw/%s.png' % (D, pid)).convert('RGBA')
FRONT = [  # (part, centre_x, top_y, flipX)
    ('s2_18', 278, 236, 0), ('s2_34', 236, 452, 0), ('s2_35', 322, 452, 0), ('s2_38', 232, 538, 0), ('s2_39', 326, 538, 0),
    ('s2_46', 228, 636, 0), ('s2_47', 332, 636, 0), ('s2_08', 278, 227, 0),
    ('s2_07', 192, 300, 0), ('s2_09', 366, 300, 0), ('s2_16', 188, 380, 0), ('s2_17', 370, 380, 0),
    ('s2_22', 186, 468, 0), ('s2_27', 372, 468, 0), ('s2_06', 196, 236, 0), ('s2_10', 362, 236, 0),
    ('s2_01', 278, 62, 0), ('s2_00', 282, -30, 0)]
SIDE = [  # facing right; s1 side pieces
    ('s1_12', 235, 238, 1), ('s1_42', 280, 380, 0), ('s1_44', 286, 495, 0), ('s1_46', 294, 600, 0),
    ('s1_09', 300, 228, 0), ('s1_17', 300, 245, 0), ('s1_03', 300, 50, 0)]
def build(spec):
    W0, H0 = 1200, 1400; c = Image.new('RGBA', (W0, H0)); ox, oy = 300, 300
    for pid, cx, ty, fl in spec:
        im = P(pid); im = im.transpose(Image.FLIP_LEFT_RIGHT) if fl else im
        c.alpha_composite(im, (int(ox + cx - im.width / 2), int(oy + ty)))
    bb = c.getbbox(); c = c.crop(bb); s = 610 / c.height
    c = c.resize((round(c.width * s), 610), Image.LANCZOS)
    cell = Image.new('RGBA', (768, 640)); cell.alpha_composite(c, (384 - c.width // 2, 10)); return cell, s
out = []
for name, spec in (('front', FRONT), ('side', SIDE)):
    cell, s = build(spec); cell.save('%s/test_rest_%s.png' % (D, name)); out.append((cell, name, s))
cur = Image.open(D + '/../parts/kiemsi-nam/assembled.png').convert('RGBA')
sheet = Image.new('RGB', (768 * 3, 640), (70, 84, 60))
for i, (im, t) in enumerate([(cur, 'hien tai (chibi)'), (out[0][0], 'bo moi: truoc'), (out[1][0], 'bo moi: nghieng (dau tam)')]):
    sheet.paste(im, (i * 768, 0), im); d = ImageDraw.Draw(sheet); d.text((i * 768 + 10, 10), t, fill=(255, 255, 255)); d.line([(i * 768, 620), (i * 768 + 768, 620)], fill=(255, 220, 0))
sheet.save(D + '/test_proportion.jpg', quality=90)
print([(n, round(s, 3)) for _, n, s in out])
