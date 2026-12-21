"""Rebuild the static browser allocation catalog from bundled global class data.

Run from the repository root with PYTHONPATH=. python tools/export_build_catalog.py.
"""
import hashlib
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
from aion2calc.kit.base import CRYSTAL_BOARDS, SP_COST, STIGMA_COST, SPEC_SLOT_LEVELS
from aion2calc.kit.game_patches import apply as apply_game_patches
from aion2calc.combat.a2log import IMPORT_ONLY_CLASSES
classes={}
for p in sorted((root/'aion2calc/data/global/classes').glob('*.json')):
 # a class scored for imported characters only (the Brawler, 0.2.530) gets planner drafts once its bundled data lists
 # its top players' picks (0.2.551)
 tops=json.loads(p.read_text(encoding='utf-8')).get('top_players') or {}
 if p.stem in IMPORT_ONLY_CLASSES and not (tops.get('skills') or tops.get('passives') or tops.get('stigmas')):
  continue
 # the class loader's reading: Season 2's data keeps the four stigma slot levels from before the 25 November patch,
 # whose fifth the patch layer adds (0.2.518)
 raw=apply_game_patches(json.loads(p.read_text(encoding='utf-8')))
 def icon(value):
  from urllib.parse import parse_qs,urlparse
  if value and value.startswith('/api/image?'):
   value=parse_qs(urlparse(value).query).get('src',[''])[0]
  return value if value and value.startswith('https://metabot.gg/') else ''
 skills=[]
 for s in raw['skills']:
  row={k:s.get(k) for k in ('id','name','kind','unlock','buyMax','max','need')}
  row['icon']=icon(s.get('icon'))
  row['specs']=[{k:e.get(k) for k in ('id','text','unlock')} for e in s.get('specs',[])]
  skills.append(row)
 boards=[]
 for b in raw['boards']:
  boards.append({k:b[k] for k in ('id','name','needLevel')} | {'nodes':[
   {k:n.get(k) for k in ('id','row','col','type','grade','cost','needLevel','label','short','skillId','skillName','skillLevels','stats')}
   for n in b['nodes']]})
 classes[p.stem]={'source':raw.get('source'),'skills':skills,'boards':boards,'budget':raw['budget']}
payload={'version':1,'classes':classes,'skill_cost':SP_COST,'stigma_cost':STIGMA_COST,
 'spec_slot_levels':SPEC_SLOT_LEVELS,'crystal_boards':list(CRYSTAL_BOARDS),
 'note':'Bundled class catalog and planner rules; not independently verified against the current installed game build. Entered point totals and bonus levels are assumptions. Catalog validation is not server/game verification.'}
# Reuse the simulator's bundled item rules; source slugs are not numeric game IDs.
import gzip
from dataclasses import fields
from aion2calc.model.stats import Stats
from aion2calc.plan import items as I
from aion2calc.plan.arcana import ARCANA_MAX_ENHANCE, BASE_ROLLS
from aion2calc.plan.pantheon import DEITIES, PROFILE_TYPES
allowed={f.name for f in fields(Stats)}-{'level','pvp','skill_bonus'}
items=[]
for entry in json.loads(gzip.decompress((root/'aion2calc/data/seed/items.json.gz').read_bytes())):
 item=entry['data'];category=item.get('category')
 if category not in {v for values in I.SLOTS.values() for v in values}|set(I.WEAPON.values()):continue
 levels=[]
 for level in range(min(20,I.max_enchant(item))+1):
  stats=I.item_stats(item,level,mode='none')
  levels.append({k:v for k,v in stats.items() if k in allowed and v>=0})
 if category in I.ARCANA_CATEGORIES:
  # An arcana card enhances to +5 (the catalog lists no "Max enhance" for it); each step adds one skill
  # option, so the planner must offer +0..+5. The catalog lists no stat change per step: the same stats.
  levels=[dict(levels[0]) for _ in range(ARCANA_MAX_ENHANCE+1)]
 rolls=[]
 for option in I.roll_options(item) if I.roll_count(item) else []:
  numbers=[abs(n) for n in I._numbers(option['range'])]
  low,high=min(numbers),max(numbers)
  unit=I._label_value(option['stat'],'1'+('%' if '%' in option['range'] else ''),False)
  rolls.append({'stat':option['stat'],'range':option['range'],'min':low,'max':high,
                'unit':{k:v for k,v in unit.items() if k in allowed and v>=0}})
 items.append({'roll_count':min(20,I.roll_count(item)),'roll_options':rolls,'slug':item['slug'],'name':item.get('name',item['slug']),'icon':item.get('icon',''),'category':category,'grade':item.get('grade',''),'required_level':int((I._numbers(item.get('meta',{}).get('Required Level','0')) or [0])[0]),'levels':levels})
payload['items']=sorted(items,key=lambda x:x['slug'])
pools=json.loads((root/'aion2calc/data/global/arcana_skill_pools.json').read_text(encoding='utf-8'))
payload['arcana_base_rolls']=BASE_ROLLS
payload['arcana_max_enhance']=ARCANA_MAX_ENHANCE
payload['arcana_pools']={}
for name,cd in classes.items():
 mapped={}
 for slot in I.ARCANA_SLOTS:
  category=I.SLOTS[slot][0]
  pool=next((p[name] for slug,p in pools.items() if slug.startswith(category.lower()) and name in p),None)
  if pool:
   mapped[slot]={'max_level':pool.get('max_level',4),'skills':[{'id':sk['id'],'name':sk['name'],'icon':sk['icon']} for sk in cd['skills'] if sk['name'] in pool.get('skills',[]) and sk['kind']!='stigma']}
 payload['arcana_pools'][name]=mapped
payload['equipment_slots']=I.SLOTS
payload['class_weapons']=I.WEAPON
payload['deities']=[{'name':name,'field':field,'profile_type':next((key for key,value in PROFILE_TYPES.items() if value==name),None)} for name,field in DEITIES]
payload['item_note']='Bundled catalog fixed stats and listed cumulative enchant bonuses. Random roll choices use the bundled source pool/ranges and entered values; ownership, current-build applicability and unsupported defensive effects are not inferred. Source slugs remain separate from numeric game IDs.'
payload['revision']=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
(root/'aion2calc/app/static/build-catalog.json').write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')

