"""Codex tree sheets (trunk | canopy | shadow on one 1254 canvas) -> clean separate parts on a shared 512 canvas,
assembled.png + metadata.json in the MAP ASSET CORE format (anchor 256,464; display 256)."""
import json, os, numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'; OUT = REPO + '/art-tests/map-asset-trees-v2'
TREES = {1: 'tree_cluster', 2: 'tree_pine_bright', 3: 'tree_bush_wide', 4: 'tree_round_small', 5: 'tree_pine_snow'}
C = 512; ANCHOR = (256, 464)
os.makedirs(OUT + '/sources', exist_ok=True)
report = {}
def components(a, rgb, haze):
    al = a.astype(np.float32)
    if haze:   # sheet 4: white fog with alpha ~60-200 around everything -> keep only opaque, coloured pixels
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(int)
        core = (al >= 245) & ((hsv[..., 1] > 45) | (hsv[..., 2] < 170))
        core = ndi.binary_opening(core, iterations=1)
    else:
        core = al > 40
    lab, n = ndi.label(core); sz = ndi.sum(np.ones_like(lab), lab, range(1, n + 1))
    return lab, sz
def part_alpha(a, mask, haze, soft=2):
    if haze:
        m = ndi.binary_fill_holes(mask)
        return (np.clip(ndi.gaussian_filter(m.astype(np.float32), 0.8), 0, 1) * 255)
    keep = ndi.binary_dilation(ndi.binary_fill_holes(mask), iterations=soft)
    return np.where(keep, a.astype(np.float32), 0)
def edge_extend(rgb, alpha):
    solid = alpha > 200
    _, (iy, ix) = ndi.distance_transform_edt(~solid, return_indices=True)
    return np.where(solid[..., None], rgb, rgb[iy, ix])
for i, tid in TREES.items():
    src = np.array(Image.open('sheet%d.png' % i).convert('RGBA'))
    Image.fromarray(src).save(OUT + '/sources/%s_sheet.png' % tid)
    rgb, a = src[..., :3], src[..., 3]; haze = (i == 4)
    lab, sz = components(a, rgb, haze)
    sl_all = ndi.find_objects(lab)
    def pick(cond):
        best = None
        for k, s_ in enumerate(sl_all):
            if s_ is None or sz[k] < 500: continue
            cy, cx = (s_[0].start + s_[0].stop) / 2, (s_[1].start + s_[1].stop) / 2
            if cond(cx, cy) and (best is None or sz[k] > sz[best]): best = k
        return best
    kc = pick(lambda x, y: x > 620 and y < 700)          # canopy: right, top
    kt = pick(lambda x, y: x < 620 and y < 700)          # trunk: left, top
    # shadow: bottom-left, low alpha -> separate label pass on alpha>10
    sh_lab, sh_n = ndi.label(ndi.binary_opening((a > 12) & (np.arange(a.shape[0])[:, None] > 800), iterations=2))
    shs = ndi.sum(np.ones_like(sh_lab), sh_lab, range(1, sh_n + 1)); ks = int(np.argmax(shs)) + 1
    parts = {}
    for name, mask in (('canopy', lab == kc + 1), ('trunk', lab == kt + 1)):
        al = part_alpha(a, mask, haze)
        ys, xs = np.nonzero(al > 8); box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        col = edge_extend(rgb.astype(np.float32), al)
        img = np.dstack([col, al]).clip(0, 255).astype(np.uint8)[box[1]:box[3], box[0]:box[2]]
        img[img[..., 3] == 0, :3] = 0
        parts[name] = Image.fromarray(img, 'RGBA')
    # shadow: rebuild as clean soft black blob from its footprint (uniform colour across the set)
    sm = ndi.binary_fill_holes(sh_lab == ks)
    ys, xs = np.nonzero(sm); box = (xs.min() - 24, ys.min() - 24, xs.max() + 25, ys.max() + 25)
    shp = np.zeros((box[3] - box[1], box[2] - box[0]), np.float32); shp[ys - box[1], xs - box[0]] = 1
    shp = ndi.gaussian_filter(shp, 9); shp = shp / shp.max() * 0.26
    simg = np.zeros(shp.shape + (4,), np.uint8); simg[..., 3] = (shp * 255).astype(np.uint8)
    parts['shadow'] = Image.fromarray(simg, 'RGBA')
    # ---- register on shared 512 canvas
    cw, ch = parts['canopy'].size; tw, th = parts['trunk'].size
    hidden = 0.45 if 'pine' in tid else 0.55             # share of trunk height tucked under the canopy
    tot_h = ch + th * (1 - hidden)
    s = min(430 / tot_h, 470 / cw)
    P = {k: v.resize((max(1, round(v.width * s)), max(1, round(v.height * s))), Image.LANCZOS) for k, v in parts.items()}
    cv_ = {k: Image.new('RGBA', (C, C)) for k in P}
    tb_x, tb_y = ANCHOR
    trunk_xy = (round(tb_x - P['trunk'].width / 2), round(tb_y - P['trunk'].height))
    trunk_top = trunk_xy[1]
    can_xy = (round(tb_x - P['canopy'].width / 2), round(trunk_top + P['trunk'].height * hidden - P['canopy'].height))
    # shadow (Luna QC: v1 was clipped at the canvas bottom). Rebuild on the canvas: footprint shape squashed into a box that,
    # with its blur, fades to zero on every side inside the 512 canvas.
    SIG = 6.0; cy = tb_y - 6; half_h = min(33, (C - 1 - cy) - 3 * SIG - 1)
    sw_ = min(0.8 * P['canopy'].width, C - 2 * (3 * SIG + 4) - 2 * abs(0.08 * P['canopy'].width)); sh_h = 2 * half_h
    fp = Image.fromarray((sm[ys.min():ys.max() + 1, xs.min():xs.max() + 1] * 255).astype(np.uint8)).resize((int(sw_), int(sh_h)), Image.LANCZOS)
    shc = np.zeros((C, C), np.float32); cx = tb_x + 0.08 * P['canopy'].width
    ox, oy = int(round(cx - sw_ / 2)), int(round(cy - half_h)); shc[oy:oy + fp.height, ox:ox + fp.width] = np.array(fp) / 255.0
    shc = ndi.gaussian_filter(shc, SIG); shc = shc / shc.max() * 0.26
    simg = np.zeros((C, C, 4), np.uint8); simg[..., 3] = (shc * 255).round().astype(np.uint8)
    P['shadow'] = Image.fromarray(simg, 'RGBA'); sh_xy = (0, 0)
    cv_['trunk'].alpha_composite(P['trunk'], trunk_xy); cv_['canopy'].alpha_composite(P['canopy'], can_xy)
    sh_c = Image.new('RGBA', (C, C)); sh_c.paste(P['shadow'], sh_xy); cv_['shadow'] = sh_c
    d = OUT + '/' + tid; os.makedirs(d, exist_ok=True)
    asm = Image.new('RGBA', (C, C))
    for k in ('shadow', 'trunk', 'canopy'):
        cv_[k].save('%s/%s.png' % (d, k)); asm.alpha_composite(cv_[k])
    asm.save(d + '/assembled.png')
    # ---- metadata: collision = trunk base ellipse; occlusion = canopy hull
    ta = np.array(cv_['trunk'])[..., 3] > 40
    base_rows = ta[tb_y - 14:tb_y + 1]; bx = np.nonzero(base_rows.any(0))[0]
    bw = max(24, int((bx.max() - bx.min()) * 0.75)); bh = max(16, int(bw * 0.32))
    t = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    coll = [[round(tb_x + bw / 2 * np.cos(q), 1), round(tb_y - bh / 2 + 2 + bh / 2 * np.sin(q), 1)] for q in t]
    ca = (np.array(cv_['canopy'])[..., 3] > 40).astype(np.uint8)
    cnts, _ = cv2.findContours(ca, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hull = cv2.convexHull(max(cnts, key=cv2.contourArea)); hull = cv2.approxPolyDP(hull, 3, True)[:, 0].tolist()
    gap = int(ndi.binary_fill_holes(ta | (ca > 0)).sum() - (ta | (ca > 0)).sum())
    exposed_top = bool((ta[:trunk_top + 3].any()) and not (ca[:trunk_top + 3].any()))
    md = {"schema": "fantasy.map-asset/1.0", "id": tid, "sizePx": [C, C], "anchorPx": list(ANCHOR), "displaySizeWorld": [256, 256],
          "units": "asset_px for polygons/anchor; world_px for display", "projection": "orthographic-topdown-2.5D", "lightDirection": "upper-left",
          "collision": {"owner": "trunk", "polygons": [coll]},
          "occlusion": {"owner": "canopy", "polygons": [hull], "fadeAlpha": 0.35, "collision": False},
          "layer": "entity",
          "parts": [{"id": "shadow", "image": "art-tests/map-asset-trees-v2/%s/shadow.png" % tid, "layer": "shadow"},
                    {"id": "trunk", "image": "art-tests/map-asset-trees-v2/%s/trunk.png" % tid, "layer": "entity", "sortY": 0},
                    {"id": "canopy", "image": "art-tests/map-asset-trees-v2/%s/canopy.png" % tid, "layer": "foreground", "sortY": 0, "fade": 0.35}],
          "source": "Codex sheet (sources/%s_sheet.png); separated, cleaned and registered by Claude" % tid}
    json.dump(md, open(d + '/metadata.json', 'w'), indent=1)
    sa = np.array(cv_['shadow'])[..., 3]
    report_edge = dict(shadow_max_alpha_last4rows=int(sa[-4:].max()), shadow_max_alpha_first4cols=int(sa[:, :4].max()), shadow_max_alpha_last4cols=int(sa[:, -4:].max()), shadow_rows=[int(np.nonzero(sa.any(1))[0].min()), int(np.nonzero(sa.any(1))[0].max())])
    report[tid] = dict(**report_edge, sheet=i, scale=round(s, 3), trunk_hidden_share=hidden, canopy_px=[cw, ch], trunk_px=[tw, th],
                       gap_px_between_trunk_canopy=gap, faint_px_removed=int(((a > 0) & (a <= 40)).sum()), haze_sheet=haze)
json.dump(report, open(OUT + '/build_report.json', 'w'), indent=1)
print(json.dumps(report, indent=0))
