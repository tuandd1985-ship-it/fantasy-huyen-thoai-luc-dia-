import json, base64, re, os
ST = os.path.expanduser('~/workspace/game-danh-quai-fantasy/staging-videotest')
src = open(f'{ST}/index.html').read()
data = json.load(open('out3/objects.json'))
parts = data['parts']; objects = data['objects']
grid = json.load(open('out3/newgrid.json'))
MM_KEY = f'k{2001 + len(parts)}'
print('parts:', len(parts), 'minimap key:', MM_KEY)

def rep(old, new, cnt=1):
    global src
    assert old in src, f'anchor missing: {old[:70]}'
    src = src.replace(old, new, cnt)

rep("window.__GAME_BUILD = 'videotest67phase3';", "window.__GAME_BUILD = 'videotest68mapsplit';")
lines = ''.join(f"    '{p['name']}': __A.{p['key']},\n" for p in parts)
rep("    'shadow_rock_03_144': __A.k230,\n", "    'shadow_rock_03_144': __A.k230,\n" + lines)
rep("  mapObj: {", "  mapImgFull: { 'bang1': __A." + MM_KEY + " },\n  mapObj: {", 1)
plines = ''.join(f'  "mapObj.{p["name"]}": "bang1",\n' for p in parts)
rep('  "mapObj.shadow_rock_03_144": "objshare",\n', '  "mapObj.shadow_rock_03_144": "objshare",\n' + plines)
objs_js = [{'a': o['a'], 'p': o['p'], 'o': o['o']} for o in objects]
bang1_js = json.dumps(objs_js, separators=(',', ':'))
i = src.index('const MAP_OBJECTS = {')
j = src.index('"hang4":[]', i)
src = src[:j] + '"bang1":' + bang1_js + ',' + src[j:]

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

rep("img.onload = () => { this.mapImgs[id] = img; if (typeof Minimap !== 'undefined') Minimap.draw(); res(true); };",
    "img.onload = () => { this.mapImgs[id] = img; if (ASSETS.mapImgFull && ASSETS.mapImgFull[id]) this.loadMapImgFull(id); if (typeof Minimap !== 'undefined') Minimap.draw(); res(true); };")
rep("  /* v0.10.22 — DẢI IDLE NPC LÀNG (npcImg)",
    """  /* v0.10.33-videotest68 — ẢNH MINIMAP TỔNG HỢP (nền + props đã dựng)
     cho map lắp ghép: nạp lười như mapImg, Minimap ưu tiên dùng thay
     tranh nền thường để minimap khớp thế giới props. */
  mapImgsFull: {},
  _mapImgFullPromises: {},
  loadMapImgFull(id) {
    if (this.mapImgsFull[id]) return Promise.resolve(true);
    if (this._mapImgFullPromises[id]) return this._mapImgFullPromises[id];
    const src = ASSETS.mapImgFull && ASSETS.mapImgFull[id]; if (!src) return Promise.resolve(false);
    this._mapImgFullPromises[id] = new Promise(res => {
      const img = new Image();
      img.onload = () => { this.mapImgsFull[id] = img; if (typeof Minimap !== 'undefined') Minimap.draw(); res(true); };
      img.onerror = () => { delete this._mapImgFullPromises[id]; res(false); };
      img.src = assetSrc(src);
    });
    return this._mapImgFullPromises[id];
  },
  /* v0.10.22 — DẢI IDLE NPC LÀNG (npcImg)""")
rep("    if (Sprites.mapImgs[md.id]) bgImg = Sprites.mapImgs[md.id];",
    "    if (Sprites.mapImgsFull && Sprites.mapImgsFull[md.id]) bgImg = Sprites.mapImgsFull[md.id];\n    else if (Sprites.mapImgs[md.id]) bgImg = Sprites.mapImgs[md.id];")
open(f'{ST}/index.html', 'w').write(src)
print('index.html updated:', len(src))

def duri(path): return 'data:image/webp;base64,' + base64.b64encode(open(path, 'rb').read()).decode()
out = ['window.__A=window.__A||{};\nwindow.__PACK_DATA=window.__PACK_DATA||{};\n']
out.append(f'__A.k158="{duri("out3/ground.webp")}";\nASSETS.mapImg.bang1=__A.k158;\n')
for p in parts:
    out.append(f'__A.{p["key"]}="{duri(p["file"])}";\nASSETS.mapObj.{p["name"]}=__A.{p["key"]};\n')
out.append(f'__A.{MM_KEY}="{duri("out3/minimap_full.webp")}";\nASSETS.mapImgFull=ASSETS.mapImgFull||{{}};\nASSETS.mapImgFull.bang1=__A.{MM_KEY};\n')
open(f'{ST}/pack-bang1.js', 'w').write(''.join(out))
print('pack-bang1.js:', os.path.getsize(f'{ST}/pack-bang1.js'))
