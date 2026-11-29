from pathlib import Path
import json,hashlib,sys
from collections import Counter
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]
manifest=json.loads((P/'asset-manifest.json').read_text())
metas={e['id']:json.loads((P/e['metadata']).read_text()) for e in manifest['assets']}
def pic(path):return Image.open(P/path).convert('RGBA')
def refs(m):
 if 'image' in m:yield m['image']
 yield from m.get('frames',[])
 for part in m.get('parts',[]):yield part['image']
checked=0
for aid,m in metas.items():
 for rel in refs(m):
  im=pic(rel);assert list(im.size)==m['sizePx'],(aid,rel,im.size)
  checked+=1
 for section in ('collision','occlusion'):
  for poly in m[section].get('polygons',[]):
   assert len(poly)>=3,(aid,section)
   assert all(0<=x<=m['sizePx'][0] and 0<=y<=m['sizePx'][1] for x,y in poly),(aid,section)
 if m.get('frames'):
  assert len(m['frames'])==len(m['durationsMs'])==8,aid
  assert all(t==100 for t in m['durationsMs']),aid
 for part in m.get('parts',[]):
  alpha=np.array(pic(part['image']))[:,:,3]
  assert alpha.min()==0 and alpha.max()>0,(aid,'missing transparency')
for aid in ('tree_oak','tree_pine','tree_birch','thatch_cottage','red_timber_house','blue_stone_house','orange_inn','wood_hut'):
 m=metas[aid];assembled=Image.new('RGBA',m['sizePx'])
 parts=m['parts']
 # Trees export shadow first, then trunk, then canopy.
 order={'shadow':0,'trunk':1,'canopy':2}
 if aid.startswith('tree_'):parts=sorted(parts,key=lambda p:order[p['id']])
 for part in parts:assembled.alpha_composite(pic(part['image']))
 path=str(Path(next(p['image'] for p in parts)).parent/'assembled.png')
 assert np.array_equal(np.array(assembled),np.array(pic(path))),(aid,'composite mismatch')
edge_pairs=0
for family,phases in [('grass_dirt',1),('river',8)]:
 for phase in range(phases):
  tiles=[]
  for n in range(16):
   m=metas[f'{family}_{n:02d}']
   tiles.append(np.array(pic(m['frames'][phase] if m.get('frames') else m['image'])))
  for a in range(16):
   for b in range(16):
    # NW1 NE2 SE4 SW8.
    if (bool(a&2),bool(a&4))==(bool(b&1),bool(b&8)):
     assert np.array_equal(tiles[a][:,-1],tiles[b][:,0]),(family,phase,a,b,'EW')
     edge_pairs+=1
    if (bool(a&8),bool(a&4))==(bool(b&1),bool(b&2)):
     assert np.array_equal(tiles[a][-1],tiles[b][0]),(family,phase,a,b,'SN')
     edge_pairs+=1
counts=Counter()
for path in P.rglob('*.png'):
 Image.open(path).verify()
 counts[path.relative_to(P).parts[0]]+=1
samplechecks=json.loads((P/'metadata/sample-checks.json').read_text())
assert all(s['pathFound'] and all(p['clearForRadius14'] for p in s['spawnSlots']) for s in samplechecks['samples'])
report=dict(logicalAssets=len(metas),imageReferencesChecked=checked,alignedCompositesChecked=8,legalEdgePairsChecked=edge_pairs,
 pngFilesByFolder=dict(counts),pngTotal=sum(counts.values()),samplePaths=3,visualAcceptance='PENDING owner/Luna',runtimeQA=False)
# Hashes are last so all delivered bytes, including reports, are covered.
target=P/'metadata/validation-report.json'
target.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
hashfile=P/'metadata/SHA256SUMS.json'
hashes={p.relative_to(P).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(P.rglob('*')) if p.is_file() and p!=hashfile}
if '--check-hashes' in sys.argv:
 expected=json.loads(hashfile.read_text())
 assert hashes==expected,'Delivery hash mismatch'
else:hashfile.write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(report,indent=2))

