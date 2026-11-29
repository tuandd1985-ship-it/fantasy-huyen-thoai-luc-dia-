import json, os, glob, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
R = r'C:/Users/Do Tuan/Desktop/fantasy-game/art-tests/map-asset-core-v1'
os.chdir(R)
A = lambda p: np.array(Image.open(p).convert('RGBA')).astype(np.float32)
def over(dst, src):
    a = src[..., 3:4] / 255; b = dst[..., 3:4] / 255; oa = a + b * (1 - a)
    rgb = (src[..., :3] * a + dst[..., :3] * b * (1 - a)) / np.maximum(oa, 1e-6)
    return np.dstack([rgb, oa * 255])
def poly_mask(polys, size):
    m = Image.new('L', size, 0); d = ImageDraw.Draw(m)
    for p in polys: d.polygon([tuple(v) for v in p], fill=255)
    return np.array(m) > 0
def fringe(img):
    """edge pixels (0<a<255) brightness vs nearby opaque interior; RGB under a==0"""
    a = img[..., 3]; edge = (a > 0) & (a < 250)
    inner = ndi.binary_erosion(a > 250, iterations=2)
    near_in = ndi.binary_dilation(edge, iterations=4) & inner
    L = img[..., :3].mean(-1)
    zero = a == 0; zrgb = img[zero][:, :3].mean(0) if zero.any() else np.zeros(3)
    # white-ish edge pixels: much brighter than interior near them and low saturation
    sat = img[..., :3].max(-1) - img[..., :3].min(-1)
    white = edge & (L > 215) & (sat < 30)
    return dict(edge_px=int(edge.sum()), edge_L=round(float(L[edge].mean()), 1) if edge.any() else None,
                inner_L=round(float(L[near_in].mean()), 1) if near_in.any() else None, white_edge_px=int(white.sum()),
                rgb_under_alpha0=[round(float(v)) for v in zrgb], stray_islands=int(ndi.label(a > 20)[1]))
rep = {}
# ---------- houses
for d in sorted(glob.glob('buildings/*')):
    md = json.load(open(d + '/metadata.json')); b = A(d + '/body.png'); r = A(d + '/roof.png'); s = A(d + '/assembled.png')
    c = over(over(np.zeros_like(b), b), r)
    diff = np.abs(c - s)[..., :].max(-1); vis = (s[..., 3] > 8) | (c[..., 3] > 8)
    ab, ar = b[..., 3] > 20, r[..., 3] > 20
    # gap: inside the house silhouette (filled) but neither layer covers
    sil = ndi.binary_fill_holes(ab | ar); gap = sil & ~ab & ~ar
    # what is seen when roof fades: body pixels covered by roof
    under = ab & ar; roof_only = ar & ~ab
    # body top edge vs roof bottom edge per column
    ys_b = np.where(ab.any(0), np.argmax(ab, 0), -1)          # top-most body px per column
    ys_r = np.where(ar.any(0), ar.shape[0] - 1 - np.argmax(ar[::-1], 0), -1)  # bottom-most roof px
    cols = (ys_b >= 0) & (ys_r >= 0)
    hang = (ys_r - ys_b)[cols]                                  # >0 roof overlaps body top (good), <0 gap
    col = poly_mask(md['collision']['polygons'], (512, 512)); occ = poly_mask(md['occlusion']['polygons'], (512, 512))
    rb = np.nonzero(ab.any(1))[0]; body_bottom = int(rb.max())
    rep[d] = dict(sizes=[b.shape[:2], r.shape[:2], s.shape[:2]], composite_max_diff=float(diff[vis].max()), composite_px_diff_gt8=int((diff[vis] > 8).sum()),
                  gap_px=int(gap.sum()), body_px_under_roof=int(under.sum()), roof_overlap_min_max=[int(hang.min()), int(hang.max())] if len(hang) else None,
                  cols_roof_not_reaching_body=int((hang < 0).sum()),
                  anchor=md['anchorPx'], body_bottom_y=body_bottom, collision_bbox=[int(np.nonzero(col.any(0))[0].min()), int(np.nonzero(col.any(1))[0].min()), int(np.nonzero(col.any(0))[0].max()), int(np.nonzero(col.any(1))[0].max())],
                  collision_outside_body_px=int((col & ~ab).sum()), collision_px=int(col.sum()),
                  roof_px_outside_occlusion=int((ar & ~occ).sum()), roof_px=int(ar.sum()), occlusion_on_body_only_px=int((occ & ab & ~ar).sum()),
                  fringe_body=fringe(b), fringe_roof=fringe(r))
# ---------- trees
for d in sorted(glob.glob('vegetation/*')):
    md = json.load(open(d + '/metadata.json')); t = A(d + '/trunk.png'); cn = A(d + '/canopy.png'); sh = A(d + '/shadow.png'); s = A(d + '/assembled.png')
    order = [p['id'] for p in md.get('parts', [])]
    layers = {'trunk': t, 'canopy': cn, 'shadow': sh}
    c = np.zeros_like(t)
    for k in (order or ['shadow', 'trunk', 'canopy']): c = over(c, layers[k])
    diff = np.abs(c - s).max(-1); vis = (s[..., 3] > 8) | (c[..., 3] > 8)
    at, ac = t[..., 3] > 20, cn[..., 3] > 20
    # trunk top must be hidden under canopy: trunk pixels just above canopy bottom
    gap = ndi.binary_fill_holes(at | ac) & ~at & ~ac
    tb = np.nonzero(at.any(1))[0]; trunk_bottom = int(tb.max()); trunk_top = int(tb.min())
    cb = int(np.nonzero(ac.any(1))[0].max())
    root_row = at[trunk_bottom - 6:trunk_bottom + 1].any(0); xs = np.nonzero(root_row)[0]
    col = poly_mask(md['collision']['polygons'], (512, 512)); occ = poly_mask(md['occlusion']['polygons'], (512, 512))
    shy = np.nonzero((sh[..., 3] > 10).any(1))[0]
    rep[d] = dict(parts_order=order, composite_max_diff=float(diff[vis].max()), composite_px_diff_gt8=int((diff[vis] > 8).sum()), gap_px=int(gap.sum()),
                  trunk_top=trunk_top, canopy_bottom=cb, trunk_hidden_under_canopy_rows=cb - trunk_top, trunk_bottom=trunk_bottom, anchor=md['anchorPx'],
                  root_span_x=[int(xs.min()), int(xs.max())], trunk_base_center=float(np.nonzero(at[trunk_bottom - 30:trunk_bottom - 10].any(0))[0].mean()),
                  collision_bbox=[int(np.nonzero(col.any(0))[0].min()), int(np.nonzero(col.any(1))[0].min()), int(np.nonzero(col.any(0))[0].max()), int(np.nonzero(col.any(1))[0].max())],
                  canopy_px_outside_occlusion=int((ac & ~occ).sum()), canopy_px=int(ac.sum()), trunk_px_in_occlusion=int((at & occ & ~ac).sum()),
                  shadow_rows=[int(shy.min()), int(shy.max())], shadow_max_alpha=float(sh[..., 3].max()), shadow_rgb=[round(float(v)) for v in sh[sh[..., 3] > 10][:, :3].mean(0)],
                  fringe_trunk=fringe(t), fringe_canopy=fringe(cn))
# ---------- rocks, bridge, chest
for d in sorted(glob.glob('rocks/*')) + ['water/wood_bridge', 'decorations/dig_chest']:
    md = json.load(open(d + '/metadata.json')); e = dict(anchor=md.get('anchorPx'), size=md.get('sizePx'), display=md.get('displaySizeWorld'))
    for f in sorted(glob.glob(d + '/*.png')):
        im = A(f); e[os.path.basename(f)] = dict(size=list(im.shape[:2]), **fringe(im))
    if 'collision' in md and md['collision'].get('polygons'):
        col = poly_mask(md['collision']['polygons'], tuple(md['sizePx']))
        main = A(d + '/sprite.png') if os.path.exists(d + '/sprite.png') else None
        if main is not None:
            a = main[..., 3] > 20; yb = int(np.nonzero(a.any(1))[0].max())
            e.update(collision_outside_sprite_px=int((col & ~a).sum()), collision_px=int(col.sum()), sprite_bottom=yb)
    rep[d] = e
# bridge composite
bd = 'water/wood_bridge'; md = json.load(open(bd + '/metadata.json'))
c = np.zeros_like(A(bd + '/deck.png'))
for k in ['rail_back', 'deck', 'rail_front']: c = over(c, A('%s/%s.png' % (bd, k)))
s = A(bd + '/assembled.png'); vis = (s[..., 3] > 8) | (c[..., 3] > 8)
rep[bd]['composite_max_diff(rail_back,deck,rail_front)'] = float(np.abs(c - s).max(-1)[vis].max())
rep[bd]['parts'] = md.get('parts'); rep[bd]['collision'] = md.get('collision'); rep[bd]['walkable'] = md.get('walkableOverride', md.get('walkable'))
json.dump(rep, open(r'C:/Users/DOTUAN~1/AppData/Local/Temp/claude/29d8c2cc925c7ca1/a49993f6-247e-48ac-a49f-eb3a1e4af3ba/scratchpad/qc_core.json', 'w'), indent=1, default=str)
for k, v in rep.items():
    print('==', k); print(json.dumps({a: b for a, b in v.items() if not a.startswith('fringe') and not a.endswith('.png')}, default=str))
    for a, b in v.items():
        if a.startswith('fringe') or a.endswith('.png'): print('  ', a, json.dumps(b))
