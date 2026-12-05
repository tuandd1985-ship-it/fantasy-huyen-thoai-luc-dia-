import numpy as np, os
from PIL import Image, ImageDraw
from defringe import defringe, skirt_mass
SRC = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2/sheetprops2')
tests = [('s1_q00', 1), ('s1_q06', 1), ('s1_q29', 2), ('s1_q31', 2), ('s1_q47', 1), ('s2_q20', 1), ('s1_q17', 0), ('s2_q27', 2)]
for name, er in tests:
    arr = np.asarray(Image.open(f'{SRC}/{name}.png')).astype(np.float32)
    new = defringe(arr, er)
    mo, so = skirt_mass(arr); mn_, sn = skirt_mass(new)
    print(f'{name} erode={er}: skirt old={mo:.0f} ({so:.1f}/100px) -> new={mn_:.0f} ({sn:.2f}/100px)')
    Image.fromarray(new.astype(np.uint8)).save(f'fixed_{name}.png')
# clean 2-col tiles: dark bg, only pine + bare tree, 3x zoom
for name in ['s1_q00', 's1_q06']:
    im = Image.open(f'{SRC}/{name}.png')
    new = Image.open(f'fixed_{name}.png')
    z = 3
    tile = Image.new('RGB', (im.size[0] * z * 2 + 12, im.size[1] * z + 20), (24, 30, 40))
    for i, p in enumerate([im, new]):
        bgc = Image.new('RGBA', im.size, (30, 52, 84, 255)); bgc.alpha_composite(p)
        tile.paste(bgc.convert('RGB').resize((im.size[0] * z, im.size[1] * z), Image.NEAREST), (i * (im.size[0] * z + 12), 20))
    d = ImageDraw.Draw(tile); d.text((4, 4), f'{name} OLD', fill=(255, 255, 0)); d.text((im.size[0] * z + 16, 4), f'{name} NEW', fill=(0, 255, 0))
    tile.save(f'tile_{name}.png'); print('tile', name, tile.size)
