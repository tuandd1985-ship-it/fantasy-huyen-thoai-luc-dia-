import json, base64, re, os
ST = os.path.expanduser('~/workspace/game-danh-quai-fantasy/staging-videotest')
OUT = '/home/hatch/workspace/game-danh-quai-fantasy/defringe-20261205/work/out34'
src = open(f'{ST}/index.html').read()
data = json.load(open(f'{OUT}/objects.json'))
parts = data['parts']; objects = data['objects']
grid = json.load(open(f'{OUT}/newgrid.json'))
MM_KEY = f'k{2001 + len(parts)}'
assert MM_KEY == 'k2137', MM_KEY

def rep(old, new, cnt=1):
    global src
    assert old in src, f'anchor missing: {old[:70]}'
    src = src.replace(old, new, cnt)

if "window.__GAME_BUILD = 'videotest69defringe';" not in src:
    rep("window.__GAME_BUILD = 'videotest68mapsplit';", "window.__GAME_BUILD = 'videotest69defringe';")
# replace existing bang1 objects array
objs_js = [{'a': o['a'], 'p': o['p'], 'o': o['o']} for o in objects]
bang1_js = json.dumps(objs_js, separators=(',', ':'))
i = src.index('const MAP_OBJECTS = {')
j1 = src.index('"bang1":', i)
j2 = src.index(',"hang4":[]', j1)
src = src[:j1] + '"bang1":' + bang1_js + src[j2:]
# collision doc for map_4
m = re.search(r'function loadCollisionData\(\) \{.*?const jobs = \[(.*?)\];', src, re.S)
uris = re.findall(r'data:application/json;base64,([A-Za-z0-9+/=]+)', m.group(1))
changed = 0
for u in uris:
    doc = json.loads(base64.b64decode(u).decode('utf-8'))
    if 'map_4' in doc:
        e = doc['map_4']
        assert e['grid'] == [100, 80] and e['world'] == [2804, 2244]
        e['grid_rle'] = grid['grid_rle']; e['blocked_pct'] = grid['blocked_pct']; e['walkable_regions'] = grid['walkable_regions']
        nu = base64.b64encode(json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).decode()
        n_all = src.count(u)
        src = src.replace(u, nu); changed += 1
        print(f'map_4 doc replaced in {n_all} place(s)')
assert changed >= 1
open(f'{ST}/index.html', 'w').write(src)
print('index.html updated:', len(src))

def duri(path): return 'data:image/webp;base64,' + base64.b64encode(open(path, 'rb').read()).decode()
out = ['window.__A=window.__A||{};\nwindow.__PACK_DATA=window.__PACK_DATA||{};\n']
out.append(f'__A.k158="{duri(f"{OUT}/ground.webp")}";\nASSETS.mapImg.bang1=__A.k158;\n')
for p in parts:
    out.append(f'__A.{p["key"]}="{duri(p["file"])}";\nASSETS.mapObj.{p["name"]}=__A.{p["key"]};\n')
out.append(f'__A.{MM_KEY}="{duri(f"{OUT}/minimap_full.webp")}";\nASSETS.mapImgFull=ASSETS.mapImgFull||{{}};\nASSETS.mapImgFull.bang1=__A.{MM_KEY};\n')
open(f'{ST}/pack-bang1.js', 'w').write(''.join(out))
print('pack-bang1.js:', os.path.getsize(f'{ST}/pack-bang1.js'))
