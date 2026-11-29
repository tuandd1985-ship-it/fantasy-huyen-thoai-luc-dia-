"""Side rig (faces RIGHT) from the cut parts: sheet3 pieces at native size, sheet1 pieces x1.8 (net ~1.0 after the
final fit, so no blur). The one-piece leg s3_04 is cut into thigh / shin / foot at the knee guard and the ankle band
(round overlap so the knee guard / boot cuff hide the seams). Output rig_side/: 768x640 layers at rest, parts.json in
the same format as the Codex rigs (canvas pivots, parent, z) so the existing run tools work unchanged."""
import json, os, sys, math, numpy as np
from PIL import Image, ImageDraw
D = sys.argv[1]; OUT = D + '/rig_side'; os.makedirs(OUT, exist_ok=True)
def P(pid, s=1.0, fl=False, rot=0):
    im = Image.open('%s/raw/%s.png' % (D, pid)).convert('RGBA')
    if fl: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if s != 1: im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    return im
S1 = 1.8
# ---- leg segments from s3_04 (raw coords, leg already faces right): hip knob, knee rivet, ankle
leg = P('s3_04'); LA = np.array(leg)
HIP, KNEE, ANK = (56, 24), (92, 160), (78, 290)
def seg(y0, y1, keep_round=None):
    a = LA.copy(); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    m = (yy >= y0) & (yy < y1)
    if keep_round:
        (cx, cy, r) = keep_round; m |= (xx - cx) ** 2 + (yy - cy) ** 2 < r ** 2
    a[..., 3] = np.where(m, a[..., 3], 0); return Image.fromarray(a)
thigh = seg(0, 168, (KNEE[0], KNEE[1], 26))         # rounded knee end under the shin's knee guard
shin = seg(118, 292, (ANK[0], ANK[1], 22))          # knee guard on top of the thigh, ankle end rounded
foot = seg(272, 999)                                # ankle band + boot covers the shin end
# ---- world layout in "sheet3 px" (origin arbitrary); centre_x / top_y as in the approved test
L = {}
def put(name, img, cx=None, ty=None, x=None, y=None):
    if x is None: x, y = cx - img.width / 2, ty
    L[name] = (img, x, y)
cape = P('s1_12', S1); put('cape', cape, 345, 585)
torso = P('s1_09', S1); put('torso', torso, 500, 560)
skirt = P('s3_05'); put('skirt', skirt, 500, 800)
head = P('s3_00'); put('head', head, 480, 330)
hb = P('s3_02'); put('hair_back', hb, 470, 250)
hf = P('s3_01'); put('hair_front', hf, 490, 270)
helm = P('s3_03'); put('helmet', helm, 480, 215)
plume = P('s1_06', 1.2); put('plume', plume, 330, 150)
ua = P('s1_17', S1); fa = P('s1_31', S1)
put('arm_r_upper', ua, 515, 600); put('arm_r_forearm', fa, 520, 770)     # front (near) arm
put('arm_l_upper', ua, 470, 605); put('arm_l_forearm', fa, 470, 775)     # far arm (drawn behind the torso)
sword = P('s1_55', S1, rot=-150)                                          # blade down/back, grip in the near fist
HIPX = {'r': 470, 'l': 515}                                               # near leg slightly forward of far leg
for side_, hx in HIPX.items():
    ox, oy = hx - HIP[0], 880 - HIP[1]
    put('leg_%s_thigh' % side_, thigh, x=ox, y=oy); put('leg_%s_shin' % side_, shin, x=ox, y=oy); put('leg_%s_foot' % side_, foot, x=ox, y=oy)
fx, fy = L['arm_r_forearm'][1] + fa.width * 0.5, L['arm_r_forearm'][2] + fa.height * 0.86
put('hand_r_sword', sword, x=fx - sword.width * 0.5 + 40, y=fy - sword.height * 0.5 + 60)
# pivots (sheet3 px)
piv = {'torso': (500, 880), 'cape': (440, 600), 'skirt': (500, 830), 'head': (480, 600), 'hair_back': (480, 600), 'hair_front': (480, 600),
       'helmet': (480, 600), 'plume': (480, 600),
       'arm_r_upper': (515, 625), 'arm_r_forearm': (520, 790), 'hand_r_sword': (fx, fy),
       'arm_l_upper': (470, 630), 'arm_l_forearm': (470, 795)}
for s_, hx in HIPX.items():
    ox, oy = hx - HIP[0], 880 - HIP[1]
    piv['leg_%s_thigh' % s_] = (ox + HIP[0], oy + HIP[1]); piv['leg_%s_shin' % s_] = (ox + KNEE[0], oy + KNEE[1]); piv['leg_%s_foot' % s_] = (ox + ANK[0], oy + ANK[1])
parent = {'torso': None, 'cape': 'torso', 'skirt': 'torso', 'head': 'torso', 'hair_back': 'head', 'hair_front': 'head', 'helmet': 'head', 'plume': 'helmet',
          'arm_r_upper': 'torso', 'arm_r_forearm': 'arm_r_upper', 'hand_r_sword': 'arm_r_forearm', 'arm_l_upper': 'torso', 'arm_l_forearm': 'arm_l_upper',
          'leg_r_thigh': 'torso', 'leg_r_shin': 'leg_r_thigh', 'leg_r_foot': 'leg_r_shin', 'leg_l_thigh': 'torso', 'leg_l_shin': 'leg_l_thigh', 'leg_l_foot': 'leg_l_shin'}
order = ['cape', 'arm_l_upper', 'arm_l_forearm', 'leg_l_thigh', 'leg_l_shin', 'leg_l_foot', 'hair_back', 'torso', 'leg_r_thigh', 'leg_r_shin', 'leg_r_foot',
         'skirt', 'head', 'hair_front', 'plume', 'helmet', 'hand_r_sword', 'arm_r_upper', 'arm_r_forearm']
# ---- fit into the 768x640 cell: feet on 620, total height 610
big = Image.new('RGBA', (1400, 1500))
for n in order:
    im, x, y = L[n]; big.alpha_composite(im, (int(round(x)) + 200, int(round(y)) + 100))
bb = big.getbbox(); k = 610 / (bb[3] - bb[1]); X0, Y0 = bb[0] - 200, bb[1] - 100
cxw = (bb[0] + bb[2]) / 2 - 200
T = lambda x, y: (384 + (x - cxw) * k, 10 + (y - Y0) * k)
meta = {'canvas': {'width': 768, 'height': 640, 'baselineY': 620}, 'note': 'side rig faces right; built from kiemsi-nam-v3-parts', 'scale_sheet3_to_cell': round(k, 4), 'parts': []}
for z, n in enumerate(order):
    im, x, y = L[n]
    w, h = round(im.width * k), round(im.height * k); sm = im.resize((w, h), Image.LANCZOS)
    lay = Image.new('RGBA', (768, 640)); tx, ty = T(x, y); lay.alpha_composite(sm, (int(round(tx)), int(round(ty))))
    lay.save('%s/%s.png' % (OUT, n)); px, py = T(*piv[n])
    meta['parts'].append({'id': n, 'file': n + '.png', 'z': z, 'parent': parent[n], 'pivot': {'x': round(px, 1), 'y': round(py, 1)}})
json.dump(meta, open(OUT + '/parts.json', 'w'), indent=1)
asm = Image.new('RGBA', (768, 640))
for n in order: asm.alpha_composite(Image.open('%s/%s.png' % (OUT, n)))
asm.save(OUT + '/assembled.png')
dbg = Image.new('RGBA', (768, 640), (70, 84, 60, 255)); dbg.alpha_composite(asm); d = ImageDraw.Draw(dbg)
for p in meta['parts']: x, y = p['pivot']['x'], p['pivot']['y']; d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(255, 0, 0)); d.text((x + 5, y - 5), p['id'][:10], fill=(255, 255, 0))
d.line([(0, 620), (768, 620)], fill=(255, 220, 0)); dbg.convert('RGB').save(D + '/rig_side_check.jpg', quality=90)
print('k', round(k, 3), 'bbox', asm.getbbox())
