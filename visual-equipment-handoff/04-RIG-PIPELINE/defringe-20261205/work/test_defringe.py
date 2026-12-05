import numpy as np, os
from PIL import Image
from defringe import defringe, halo_score
SRC = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2/sheetprops2')
tests = [('s1_q00', 1), ('s1_q06', 1), ('s1_q29', 2), ('s1_q31', 2), ('s1_q47', 1), ('s2_q20', 1), ('s1_q17', 0), ('s2_q27', 2)]
BGS = {'dark': (30, 52, 84), 'grey': (128, 128, 128), 'shade': (168, 188, 216)}
tiles = []
for name, er in tests:
    im = Image.open(f'{SRC}/{name}.png')
    arr = np.asarray(im).astype(np.float32)
    new = defringe(arr, er)
    for tag, a in [('old', arr), ('new', new)]:
        s, _ = halo_score(a, BGS['dark'])
        print(f'{name} erode={er} {tag}: halo@dark={s:.3f}')
    Image.fromarray(new.astype(np.uint8)).save(f'fixed_{name}.png')
    # side-by-side tile on shaded snow bg, 2x zoom
    for tag, a in [('old', arr), ('new', new)]:
        bgc = Image.new('RGBA', im.size, BGS['shade'] + (255,))
        bgc.alpha_composite(Image.fromarray(a.astype(np.uint8)))
        tiles.append((f'{name} {tag}', bgc.resize((im.size[0] * 2, im.size[1] * 2), Image.NEAREST)))
W = max(t[1].size[0] for t in tiles); H = sum(t[1].size[1] + 18 for t in tiles)
sheet = Image.new('RGB', (W * 2, max(t[1].size[1] + 18 for t in tiles) * (len(tiles) // 2)), (40, 40, 40))
from PIL import ImageDraw
d = ImageDraw.Draw(sheet)
for i, (label, t) in enumerate(tiles):
    x = (i % 2) * W; y = (i // 2) * (t.size[1] + 18)
    sheet.paste(t.convert('RGB'), (x, y + 18)); d.text((x + 4, y + 3), label, fill=(255, 255, 0))
sheet.save('test_tiles.png'); print('tiles saved', sheet.size)
