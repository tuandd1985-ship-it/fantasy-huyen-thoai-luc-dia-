import numpy as np, os, json
from PIL import Image
from scipy import ndimage
SRC = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2/sheetprops2')
man = {p['name']: p for p in json.load(open(os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2/sheetprops2_manifest.json')))}

def find_punch(rgba):
    C = rgba[..., :3].astype(np.float32); a_old = rgba[..., 3].astype(np.float32) / 255.0
    core = a_old >= 0.5
    mn = C.min(axis=2); mx = C.max(axis=2)
    S = (mx - mn) / np.maximum(mx, 1)
    bg_like = (mn > 215) & (S < 0.15) & (C[..., 0] >= C[..., 2] - 4)
    lab, n = ndimage.label(bg_like & core)
    H, W = core.shape
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))) - {0}
    punches = []
    for l in range(1, n + 1):
        if l in border: continue
        m = lab == l
        if m.sum() >= 60 and a_old[m].mean() > 0.85:
            # grow into warm smooth shadow rim
            grow = m.copy()
            for _ in range(5):
                dil = ndimage.binary_dilation(grow) & core & ~grow
                cand = dil & (mn > 175) & (S < 0.20) & (C[..., 0] >= C[..., 2] - 8)
                if not cand.any(): break
                grow = grow | cand
            punches.append(grow)
    if not punches: return None
    out = np.zeros_like(core)
    for p in punches: out |= p
    return out

for name in sorted(man):
    arr = np.asarray(Image.open(f'{SRC}/{name}.png')).astype(np.float32)
    p = find_punch(arr)
    if p is not None:
        print(f'{name}: PUNCH {int(p.sum())} px ({100*p.sum()/max((arr[...,3]>=127).sum(),1):.0f}% of core)')
print('scan done')
