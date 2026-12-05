import json, base64, os
ST = os.path.expanduser('~/workspace/game-danh-quai-fantasy/staging-videotest')
data = json.load(open('out2/objects.json')); parts = data['parts']
def duri(path): return 'data:image/webp;base64,' + base64.b64encode(open(path, 'rb').read()).decode()
out = ['window.__A=window.__A||{};\nwindow.__PACK_DATA=window.__PACK_DATA||{};\n']
out.append(f'__A.k158="{duri("out2/clean_ground.webp")}";\nASSETS.mapImg.bang1=__A.k158;\n')
for p in parts:
    out.append(f'__A.{p["key"]}="{duri(p["file"])}";\nASSETS.mapObj.{p["name"]}=__A.{p["key"]};\n')
out.append(f'__A.k2172="{duri("out2/minimap_full.webp")}";\nASSETS.mapImgFull=ASSETS.mapImgFull||{{}};\nASSETS.mapImgFull.bang1=__A.k2172;\n')
open(f'{ST}/pack-bang1.js', 'w').write(''.join(out))
print('pack-bang1.js:', os.path.getsize(f'{ST}/pack-bang1.js'))
