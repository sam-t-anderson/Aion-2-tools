"""Refresh unmodified icons referenced by the bundled catalogs (network required)."""
import argparse
import concurrent.futures
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen
root=Path(__file__).resolve().parents[1]/'aion2calc/app/static'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--additional',type=Path,help='Validated source skill references produced by refresh_assets.py')
parser.add_argument('--refresh-existing',action='store_true')
parser.add_argument('--mirrors',type=Path,help='Second sources for skill icons, from refresh_assets.py: {metabot skill URL: DBAion2 icon URL}')
args=parser.parse_args()
out=root/'game-assets';out.mkdir(exist_ok=True)
build=json.loads((root/'build-catalog.json').read_text(encoding='utf-8'))
craft=json.loads((root/'crafting-catalog.json').read_text(encoding='utf-8'))
urls={s['icon'] for c in build['classes'].values() for s in c['skills'] if s['icon']}
urls|={s['icon'] for s in craft['items'].values() if s['icon']}
# An item whose metabot.gg page shows no icon is listed with a null one (45 items since 0.2.548): the app draws
# its placeholder, and there is nothing to fetch.
item_icons=[item for item in build.get('items',[]) if (item.get('icon') or '').startswith('https://metabot.gg/web/aion2/items/')]
urls|={item['icon'] for item in item_icons}
urls|={'https://metabot.gg/web/aion2/classes/'+c+'.webp' for c in build['classes']}
# The dungeon Odyle Energy icon (the game's Odyle Energy recharge item), shown beside an Odyle Energy readout.
ODYLE_ENERGY='https://metabot.gg/web/aion2/items/icon_item_odenergy_a_001a.webp'
urls.add(ODYLE_ENERGY)
references={'metabot:item-icon:icon_item_odenergy_a_001a':{'namespace':'metabot','kind':'item-icon','id':'icon_item_odenergy_a_001a','url':ODYLE_ENERGY}}
for c in build['classes'].values():
 for skill in c['skills']:
  if skill['icon']:references['metabot:skill:'+str(skill['id'])]={'namespace':'metabot','kind':'skill','id':str(skill['id']),'url':skill['icon']}
for key,item in craft['items'].items():
 if item['icon']:references['gamers4life:item:'+key]={'namespace':'gamers4life','kind':'item','id':key,'url':item['icon']}
for item in item_icons:
 references['metabot:item-slug:'+item['slug']]={'namespace':'metabot','kind':'item-slug','id':item['slug'],'url':item['icon']}
if args.additional:
 import re
 extra=json.loads(args.additional.read_text(encoding='utf-8'))
 if not isinstance(extra,list) or len(extra)>10000:raise ValueError('Invalid extra skill reference list')
 for row in extra:
  if not isinstance(row,dict) or not re.fullmatch(r'[1-9][0-9]{0,18}',str(row.get('id',''))):raise ValueError('Invalid source skill ID')
  expected='https://metabot.gg/web/aion2/skills/'+str(row['id'])+'.webp'
  if row.get('url')!=expected:raise ValueError('Source skill icon does not agree with its ID')
  urls.add(expected);references['metabot:skill:'+str(row['id'])]={'namespace':'metabot','kind':'skill','id':str(row['id']),'url':expected}
import re
MIRROR=re.compile(r'https://dbaion2\.ru/icons/[A-Za-z0-9_]{1,80}\.webp')
mirrors={}
if args.mirrors:
 raw=json.loads(args.mirrors.read_text(encoding='utf-8'))
 if not isinstance(raw,dict) or len(raw)>10000:raise ValueError('Invalid mirror list')
 for key,alt in raw.items():
  if not re.fullmatch(r'https://metabot\.gg/web/aion2/skills/[1-9][0-9]{0,18}\.webp',str(key)) or not isinstance(alt,str) or not MIRROR.fullmatch(alt):
   raise ValueError('Invalid mirror entry')
  mirrors[key]=alt
def download(source,path):
 with urlopen(Request(source,headers={'User-Agent':'Aion2Calc asset snapshot (+https://github.com/sam-t-anderson/Aion-2-tools)'}),timeout=25) as r:
  data=r.read(256*1024+1)
 if len(data)>256*1024 or not data.startswith(b'RIFF') or data[8:12]!=b'WEBP':raise ValueError('Not a bounded WebP')
 path.write_bytes(data)
def fetch(url):
 name=hashlib.sha256(url.encode()).hexdigest()[:24]+'.webp'
 path=out/name
 if args.refresh_existing or not path.exists():
  download(url,path)
 return url,'game-assets/'+name
def from_mirror(url):
 name=hashlib.sha256(url.encode()).hexdigest()[:24]+'.webp'
 download(mirrors[url],out/name)
 return 'game-assets/'+name
result={};failed=[];kept=[];mirrored={}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
 futures={pool.submit(fetch,u):u for u in sorted(urls)}
 for f in concurrent.futures.as_completed(futures):
  try:u,path=f.result();result[u]=path
  except Exception:
   u=futures[f];name=hashlib.sha256(u.encode()).hexdigest()[:24]+'.webp'
   # Checking an icon it already holds again (--refresh-existing) and the source refusing or failing: keep the
   # icon it has rather than drop it from the snapshot. Only an icon it never had counts as missing.
   # A skill icon it never had and metabot.gg would not serve: the same game icon from DBAion2, filed under the
   # metabot URL the app looks it up by, and recorded in fetched_from.
   if (out/name).exists():kept.append(u);result[u]='game-assets/'+name
   elif u in mirrors:
    try:result[u]=from_mirror(u);mirrored[u]=mirrors[u]
    except Exception:failed.append(u)
   else:failed.append(u)
manifest={'retrieved_at':datetime.now(timezone.utc).isoformat(),'sources':['https://metabot.gg/','https://gamers4.life/aion-2/database/en/crafting-calculator/'],'note':'Unmodified game icons referenced by bundled catalogs. Game art belongs to its owners; source URL namespaces are kept separate. Missing assets retain remote-source fallback.','references':references,'assets':dict(sorted(result.items())),'missing':sorted(failed)}
if mirrored:manifest['sources'].append('https://dbaion2.ru/');manifest['fetched_from']=dict(sorted(mirrored.items()))
(root/'game-assets.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
(root/'game-assets.js').write_text('/* Source-attributed, unmodified game icon snapshot. See game-assets.json. */\nwindow.A2BundledAssets={base:new URL(".",document.currentScript.src).href,files:'+json.dumps(manifest['assets'],separators=(',',':'))+'};\n',encoding='utf-8')
print('Bundled',len(result),'assets;',len(failed),'missing;',sum(p.stat().st_size for p in out.iterdir()),'bytes')
if failed:print('Missing source URLs:',json.dumps(failed))
if mirrored:print(f'::warning::{len(mirrored)} skill icons fetched from DBAion2 instead of metabot.gg')
if kept:print(f'::warning::{len(kept)} icons could not be checked again; kept the copies already held')
