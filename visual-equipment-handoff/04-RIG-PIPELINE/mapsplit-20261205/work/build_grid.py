import json, numpy as np
from scipy import ndimage

H, W = 2244, 2804
GW, GH = 100, 80
CW, CH = W/GW, H/GH
old = np.array(json.load(open('map4_grid.json')), dtype=bool)
data = json.load(open('out2/objects.json'))
manF = data['propsF']; bridges = data['bridges']

arr = np.asarray(__import__('PIL.Image', fromlist=['Image']).open('bang1_orig.png')).astype(np.float32)/255.0
R, G, B = arr[..., 0], arr[..., 1], arr[..., 2]
mx = arr.max(axis=2); mn = arr.min(axis=2)
S = np.where(mx > 0, (mx-mn)/np.maximum(mx, 1e-6), 0)
water_px = (B > R + 0.08) & (G > R + 0.05) & (B > 0.35) & (S > 0.22)

def cell_center_water(gx, gy):
    return bool(water_px[int((gy+0.5)*CH), int((gx+0.5)*CW)])

def measure_widths(bmp):
    out = {}
    for name, bi in bridges.items():
        cx, cy = bi['cx'], bi['cy']; ax = np.array(bi['axis']); perp = np.array([-ax[1], ax[0]])
        widths = []
        for soff in (-0.5, -0.25, 0, 0.25, 0.5):
            p0 = np.array([cx, cy]) + ax * (soff * bi['S'])
            # walk along perp in both dirs from center until blocked cell
            cnt = 0
            for sgn in (1, -1):
                for k in range(1, 12):
                    p = p0 + perp * sgn * k * 14
                    gx, gy = int(p[0]/CW), int(p[1]/CH)
                    if 0 <= gx < GW and 0 <= gy < GH and not bmp[gy, gx]: cnt += 1
                    else: break
            gx, gy = int(p0[0]/CW), int(p0[1]/CH)
            widths.append((cnt + (0 if bmp[gy, gx] else 1)) * CW)
        out[name] = {'min': round(min(widths)), 'avg': round(sum(widths)/len(widths)), 'corridor_w': round(bi['corridor_w'])}
    return out

before = measure_widths(old)
print('BEFORE widths:', json.dumps(before))

new = old.copy()
# 1) clear prop clusters
clusters = json.load(open('grid_clusters.json'))
labels = np.load('grid_labels.npy')
touched = set()
for o in data['objects']:
    for cid in o.get('clusters', []): touched.add(cid)
freed = 0
for cid in touched:
    cells = labels == cid
    freed += int((cells & new).sum())
    new[cells] = False
print('clusters cleared:', len(touched), 'cells freed:', freed)

# 2) prop footprints from masks2
nfoot = 0
for gi, g in enumerate(manF):
    mask = np.load(f'masks2/prop_{gi:02d}.npy')
    ys, xs = np.where(mask)
    by1 = ys.max()+1; h = by1 - ys.min()
    bandH = int(min(30, max(14, 0.25*h)))
    band = mask.copy(); band[:by1-bandH, :] = False
    pys, pxs = np.where(band)
    cells = set()
    for py, px in zip(pys[::3], pxs[::3]):
        cells.add((int(py/CH), int(px/CW)))
    # also dense pass on bottom 6 rows to not miss thin trunks
    pys, pxs = np.where(mask[by1-6:by1, :])
    for py, px in zip(pys, pxs):
        cells.add((int((by1-6+py)/CH), int(px/CW)))
    for (gy, gx) in cells:
        if 0 <= gy < GH and 0 <= gx < GW and not new[gy, gx]:
            new[gy, gx] = True; nfoot += 1
print('footprint cells set:', nfoot)

# 3) bridges
for name, bi in bridges.items():
    bx0, by0, bx1, by1 = bi['bbox']
    gx0 = max(0, int((bx0-44)/CW)); gx1 = min(GW-1, int((bx1+44)/CW))
    gy0 = max(0, int((by0-44)/CH)); gy1 = min(GH-1, int((by1+44)/CH))
    mask = np.load(f'masks2/bridge_{name}.npy')
    maskd = ndimage.binary_dilation(mask, iterations=6)
    ax = np.array(bi['axis']); perp = np.array([-ax[1], ax[0]])
    c = np.array([bi['cx'], bi['cy']])
    for gy in range(gy0, gy1+1):
        for gx in range(gx0, gx1+1):
            p = np.array([(gx+0.5)*CW, (gy+0.5)*CH])
            rel = p - c
            s_, t_ = rel @ ax, rel @ perp
            in_corr = abs(s_) <= bi['half_len'] and abs(t_) <= bi['corridor_w']/2
            if in_corr and (maskd[int(p[1]), int(p[0])] or not old[gy, gx]):
                new[gy, gx] = False
            elif new[gy, gx] == False and cell_center_water(gx, gy) and not in_corr:
                new[gy, gx] = True   # old walkable water outside corridor -> blocked
print('bridge pass done')

# 4) verify regions / portals / zones
lab2, n2 = ndimage.label(~new)
sizes2 = ndimage.sum_labels(np.ones_like(lab2, dtype=np.float32), lab2, np.arange(1, n2+1))
big = int(np.argmax(sizes2)) + 1
print('walkable regions:', n2, 'largest:', int(sizes2[big-1]), 'old walkable:', int((~old).sum()), 'new walkable:', int((~new).sum()))
print('blocked: old', int(old.sum()), '-> new', int(new.sum()))
def check_pt(name, fx, fy):
    gx, gy = int(fx*GW), int(fy*GH)
    ok = (0 <= gx < GW and 0 <= gy < GH and lab2[gy, gx] == big)
    if not ok:
        # nearest walkable-in-big cell distance
        ys, xs = np.where(lab2 == big)
        d = np.sqrt((xs-gx)**2 + (ys-gy)**2).min()
        print(f'  PT {name} ({gx},{gy}): NOT in big region, nearest big cell {d:.1f} cells')
    else:
        print(f'  PT {name} ({gx},{gy}): OK')
check_pt('portal-zone', 0.565, 0.344)
check_pt('safe', 0.485, 0.881)
check_pt('elite', 0.035, 0.044)
check_pt('boss', 0.945, 0.056)
check_pt('link-west', 0.03, 0.5)
check_pt('link-ne', 0.97, 0.22)
check_pt('link-se', 0.97, 0.78)
check_pt('link-south', 0.5, 0.97)
after = measure_widths(new)
print('AFTER widths:', json.dumps(after))
diff_blocked = int((new & ~old).sum()); diff_freed = int((old & ~new).sum())
print('cells newly blocked:', diff_blocked, '| cells freed:', diff_freed)
# encode RLE
rows = []
for gy in range(GH):
    runs = []
    gx = 0
    while gx < GW:
        if new[gy, gx]:
            a = gx
            while gx < GW and new[gy, gx]: gx += 1
            b = gx - 1
            runs.append(str(a) if a == b else f'{a}-{b}')
        else: gx += 1
    rows.append(','.join(runs))
json.dump({'grid': new.astype(int).tolist(), 'grid_rle': rows,
           'blocked_pct': round(100*new.mean(), 1), 'walkable_regions': int(n2),
           'before_widths': before, 'after_widths': after,
           'newly_blocked': diff_blocked, 'freed': diff_freed},
          open('out2/newgrid.json', 'w'), indent=1)
print('saved out2/newgrid.json')
