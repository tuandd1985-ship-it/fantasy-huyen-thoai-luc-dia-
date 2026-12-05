import numpy as np
from PIL import Image
import os
SRC = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2/sheetprops2')
for name in ['s1_q06', 's1_q00']:
    im = Image.open(f'{SRC}/{name}.png')
    a = np.asarray(im)
    Image.fromarray(a[..., 3]).save(f'alpha_{name}.png')
    # scanline through middle: print alpha + RGB every 2px
    y = a.shape[0] // 2
    row = a[y]
    s = ' '.join(f'{int(px[3])}' for px in row[::4])
    print(name, 'row', y, 'alpha:', s)
    # how many px have alpha in (10..140) INSIDE the bbox interior (surrounded by opaque)?
    al = a[..., 3].astype(int)
    print(name, 'unique alpha count:', len(np.unique(al)), 'alpha values sample:', np.unique(al)[::16])
