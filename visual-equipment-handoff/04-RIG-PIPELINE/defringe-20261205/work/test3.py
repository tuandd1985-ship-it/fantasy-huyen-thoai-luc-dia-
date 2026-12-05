import numpy as np, os
from PIL import Image, ImageDraw
from defringe import defringe, skirt_mass
from erode_policy import erode_for
SRC = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2/sheetprops2')
for name in ['s1_q00', 's1_q06', 's1_q09', 's1_q29', 's1_q31', 's1_q47', 's1_q51', 's2_q20', 's1_q17', 's2_q27', 's1_q13', 's2_q05']:
    im = Image.open(f'{SRC}/{name}.png')
    arr = np.asarray(im).astype(np.float32)
    er = erode_for(name, im.size[0], im.size[1])
    new = defringe(arr, er)
    mo, so = skirt_mass(arr); mn_, sn = skirt_mass(new)
    # core area retention
    ao = float((arr[..., 3] >= 127).mean()); an = float((new[..., 3] >= 127).mean())
    print(f'{name} erode={er}: skirt {so:.1f} -> {sn:.2f} /100px; core area {ao:.3f} -> {an:.3f}')
    Image.fromarray(new.astype(np.uint8)).save(f'fixed_{name}.png')
    z = 3
    tile = Image.new('RGB', (im.size[0] * z * 2 + 12, im.size[1] * z + 20), (24, 30, 40))
    for i, p in enumerate([im, Image.fromarray(new.astype(np.uint8))]):
        bgc = Image.new('RGBA', im.size, (30, 52, 84, 255)); bgc.alpha_composite(p)
        tile.paste(bgc.convert('RGB').resize((im.size[0] * z, im.size[1] * z), Image.NEAREST), (i * (im.size[0] * z + 12), 20))
    d = ImageDraw.Draw(tile); d.text((4, 4), f'{name} OLD', fill=(255, 255, 0)); d.text((im.size[0] * z + 16, 4), 'NEW', fill=(0, 255, 0))
    tile.save(f'tile_{name}.png')
print('done')
