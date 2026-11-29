"""Collision for lang_khoi_dau from layers: a cell stays blocked only if footprints / terrain / water explain it.
Never blocks a cell that was open. Gate patch rows 80-92 cols 42-57 kept from gate-fg-v1."""
import numpy as np, json, cv2
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
REPO = r'C:/Users/Do Tuan/Desktop/fantasy-game'
COLL = REPO + '/art-tests/maps-desktop-v2/maps_collision.json'; OUT = REPO + '/art-tests/maps/lang-layers-v1'
F = np.load('F4.npy'); T = np.load('T4.npy'); water = np.load('water.npy'); lab1 = np.load('obj_lab.npy')
H = W = 2800; cell = 28; G = 100
cj = json.load(open(COLL, encoding='utf-8')); L = cj['lang_khoi_dau']
def dec(row):
    b = set()
    for s_ in (row.split(',') if row else []):
        p, _, q = s_.partition('-'); b.update(range(int(p), int(q or p) + 1))
    return b
def enc(cols):
    cols = sorted(cols); out = []; i = 0
    while i < len(cols):
        j = i
        while j + 1 < len(cols) and cols[j + 1] == cols[j] + 1: j += 1
        out.append(str(cols[i]) if i == j else '%d-%d' % (cols[i], cols[j])); i = j + 1
    return ','.join(out)
old = np.zeros((G, G), bool)
for r, row in enumerate(L['grid_rle']):
    for c in dec(row): old[r, c] = True
cov = lambda m: m.reshape(G, cell, G, cell).mean((1, 3))
fF, fT, fW = cov(F), cov(T), cov(water)
explained = (fF >= 0.25) | (fT >= 0.35) | (fW >= 0.35)
# every footprint blob blocks at least the cells along its contact line (thin trunks, poles)
fl, fn = ndi.label(F)
for sl in ndi.find_objects(fl):
    y1 = sl[0].stop - 1; xs_ = range(sl[1].start, sl[1].stop)
    for yy in (y1, max(sl[0].start, y1 - 8)):
        for xx in xs_[::7]:
            explained[yy // cell, xx // cell] = True
foot_cells = explained.copy()
new = old & explained
gate = np.zeros((G, G), bool); gate[80:93, 42:58] = True
new[gate] = old[gate]
new[0, :] = new[-1, :] = new[:, 0] = new[:, -1] = True
lab_, n = ndi.label(~new)
sz = ndi.sum(np.ones_like(lab_), lab_, range(1, n + 1)); main = 1 + int(np.argmax(sz))
pockets = (~new) & (lab_ != main)
print('opened', int((old & ~new).sum()), 'cells; regions', n, 'pocket cells', int(pockets.sum()))
new |= pockets                                    # unreachable pockets under canopies stay blocked (no change in play)
lab_, n = ndi.label(~new)
rows_changed = [r for r in range(G) if (new[r] != old[r]).any()]
patch = {str(r): {"old": L['grid_rle'][r], "new": enc(np.nonzero(new[r])[0])} for r in rows_changed}
for r in rows_changed: L['grid_rle'][r] = enc(np.nonzero(new[r])[0])
before = round(100 * old.mean(), 1); L['blocked_pct'] = round(100 * new.mean(), 1); L['walkable_regions'] = int(n)
L['layers_fix_2026_11_29'] = "only footprints (trunks, wall/rock/pole bases), terrain and water block; canopies, roofs, banners are overhead (art-tests/maps/lang-layers-v1)"
json.dump(cj, open(COLL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(dict(map='lang_khoi_dau', file='art-tests/maps-desktop-v2/maps_collision.json', blocked_pct_before=before,
               blocked_pct_after=L['blocked_pct'], cells_opened=int((old & ~new).sum()), walkable_regions=int(n),
               rows_changed=rows_changed, rows=patch), open(OUT + '/collision_patch.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('blocked', before, '->', L['blocked_pct'], 'regions', n, 'rows changed', len(rows_changed))
np.save('grid_old.npy', old); np.save('grid_new.npy', new)
