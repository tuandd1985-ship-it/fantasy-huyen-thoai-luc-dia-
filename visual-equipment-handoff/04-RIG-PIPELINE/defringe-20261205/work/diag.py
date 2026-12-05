import numpy as np
from PIL import Image
from scipy import ndimage
import os
SRC = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2/sheetprops2')
for name in ['s1_q00', 's1_q06', 's1_q29', 's1_q31', 's2_q00', 's1_q47']:
    im = Image.open(f'{SRC}/{name}.png')
    a = np.asarray(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    mask = al > 127
    print(f'== {name} size={im.size} alpha: opaque={int((al>250).sum())} semi={int(((al>0)&(al<=250)).sum())} zero={int((al==0).sum())}')
    # distance inside mask
    dist = ndimage.distance_transform_edt(mask)
    mx = rgb.max(axis=2); mn = rgb.min(axis=2)
    S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    pale = mask & (mn > 232) & (S < 0.10)
    print(f'   pale-opaque px (min>232,S<.10): {int(pale.sum())} ({100*pale.sum()/max(mask.sum(),1):.1f}% of mask)')
    for d0, d1 in [(0, 1.5), (1.5, 3), (3, 6), (6, 12), (12, 999)]:
        band = mask & (dist >= d0) & (dist < d1)
        pb = pale & (dist >= d0) & (dist < d1)
        print(f'   dist {d0}-{d1}: px={int(band.sum())} pale={int(pb.sum())} ({100*pb.sum()/max(band.sum(),1):.0f}%)')
    # bottom rows profile: pale fraction per row in lowest 25% of mask
    ys = np.where(mask.any(axis=1))[0]
    y0, y1 = ys.min(), ys.max()
    for fr in [0.80, 0.88, 0.94, 0.98]:
        y = int(y0 + (y1 - y0) * fr)
        row = mask[y]; prow = pale[y]
        print(f'   row@{fr:.2f} (y={y}): maskpx={int(row.sum())} pale={int(prow.sum())}')
    # semi-transparent edge pixel colors (the AA ring): mean RGB of 0<alpha<=250
    semi = (al > 0) & (al <= 250)
    if semi.sum():
        print(f'   semi px mean RGB: {rgb[semi].mean(axis=0).round(0)}')
