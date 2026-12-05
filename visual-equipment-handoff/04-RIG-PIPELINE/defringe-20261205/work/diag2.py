import numpy as np
from PIL import Image
import os
SRC = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2/sheetprops2')
for name in ['s1_q06', 's1_q00']:
    a = np.asarray(Image.open(f'{SRC}/{name}.png')).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3] / 255.0
    print(f'== {name}')
    hist, _ = np.histogram(al, bins=[0, .01, .1, .25, .5, .75, .9, .99, 1.01])
    print('   alpha hist [0,.01,.1,.25,.5,.75,.9,.99,1]:', hist)
    # un-premultiply from white: T = (C - (1-a)*255)/a
    semi = (al > 0.02) & (al < 0.98)
    T = (rgb[semi] - (1 - al[semi])[:, None] * 255) / al[semi][:, None]
    print(f'   semi px: {int(semi.sum())}; un-premult T: mean={T.mean(axis=0).round(0)} min={T.min(axis=0).round(0)} max={T.max(axis=0).round(0)} frac_out_of_gamut={float(((T<0)|(T>255)).any(axis=1).mean()):.2f}')
    # foot band: lowest 12% rows of bbox with any alpha>0
    ys = np.where((al > 0.02).any(axis=1))[0]
    y1 = ys.max(); y0 = int(y1 - 0.12 * (y1 - ys.min()))
    foot = al[y0:y1 + 1] > 0.02
    fa = al[y0:y1 + 1][foot]; frgb = rgb[y0:y1 + 1][foot]
    print(f'   foot band rows {y0}-{y1}: px={int(foot.sum())} alpha mean={fa.mean():.2f} frac alpha<0.5: {float((fa<0.5).mean()):.2f} RGB mean={frgb.mean(axis=0).round(0)}')
    # where are low-alpha pixels? vertical profile of count(alpha in (0.02,0.6)) per row decile
    low = (al > 0.02) & (al < 0.6)
    H = al.shape[0]
    prof = [int(low[int(H * i / 10):int(H * (i + 1) / 10)].sum()) for i in range(10)]
    print('   low-alpha px per row-decile (top->bottom):', prof)
