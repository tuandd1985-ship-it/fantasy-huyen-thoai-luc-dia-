import numpy as np, os, json
from PIL import Image
from defringe import defringe, skirt_mass
from erode_policy import erode_for
BASE = os.path.expanduser('~/workspace/game-danh-quai-fantasy/mapsplit-20261205/work2')
SRC = f'{BASE}/sheetprops2'
DST = os.path.expanduser('~/workspace/game-danh-quai-fantasy/defringe-20261205/work/sheetprops3')
os.makedirs(DST, exist_ok=True)
PUNCH = {'s1_q51', 's1_q52', 's1_q53', 's1_q54', 's1_q55'}
man = json.load(open(f'{BASE}/sheetprops2_manifest.json'))
table = []
for p in man:
    name = p['name']
    im = Image.open(f'{SRC}/{name}.png')
    arr = np.asarray(im).astype(np.float32)
    er = erode_for(name, im.size[0], im.size[1])
    new = defringe(arr, er, punch=name in PUNCH)
    Image.fromarray(new.astype(np.uint8)).save(f'{DST}/{name}.png')
    mo, so = skirt_mass(arr); mn_, sn = skirt_mass(new)
    ao = float((arr[..., 3] >= 127).sum()); an = float((new[..., 3] >= 127).sum())
    table.append({'name': name, 'erode': er, 'punch': name in PUNCH, 'skirt_old': round(so, 2),
                  'skirt_new': round(sn, 3), 'core_retention': round(an / max(ao, 1), 3)})
    print(f"{name}: erode={er} skirt {so:.1f} -> {sn:.2f}, core kept {an/max(ao,1):.3f}")
json.dump(table, open('qc_table.json', 'w'), indent=1)
bad = [t for t in table if t['skirt_new'] > 0.5 or t['core_retention'] < 0.90]
print('total:', len(table), 'flagged:', json.dumps(bad, indent=1))
