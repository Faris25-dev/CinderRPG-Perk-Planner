import json, re
d=json.load(open('/tmp/build/perks_raw.json'))
TREES=["GLOBAL","KNIGHT","SAMURAI","SPEARSAINT","BERSERKER","DESTRUCTION","RESTORATION","CONJURATION","ABJURATION","CULINARIAN","DRUNKARD","ARCANIST","APOTHECARIAN","ARCHER","BALLISTAS","TREASURE_HUNTER","BARD","THIEF","ASSASSIN","SWASHBUCKLER","COLLECTOR","CHARMER","ENCHANTER","SMITH"]
MAST={"KNIGHT":"Knight","SAMURAI":"Samurai","SPEARSAINT":"Spearsaint","BERSERKER":"Berserker","DESTRUCTION":"Destruction","RESTORATION":"Restoration","CONJURATION":"Conjuration","ABJURATION":"Abjuration","CULINARIAN":"Farming","DRUNKARD":"Farming","ARCANIST":"Mining","APOTHECARIAN":"Farming","ARCHER":"Archer","BALLISTAS":"Ballistas","TREASURE_HUNTER":"Scavenging","BARD":"Charisma","THIEF":"Scavenging","ASSASSIN":"Assassin","SWASHBUCKLER":"Swashbuckler","COLLECTOR":"Scavenging","CHARMER":"Charisma","ENCHANTER":"Mining","SMITH":"Mining"}
UNITS=["PERCENT","SECONDS","TICKS","BLOCKS","TIMES","HEALTH","MANA","FORTITUDE","DAMAGE","BUILDUP","STACKS","HITS","COUNT","HEARTS","DEGREES"]
ICONS=json.load(open('/tmp/jar/assets/cinderextras2/perks/icons.json'))['icons']
RULES=json.load(open('/tmp/build/rules.json'))
lines=d['lines']; LID=[l['id'] for l in lines]
def num(x): return int(x) if x==int(x) else round(x,3)
out={'trees':[[t, MAST.get(t)] for t in TREES],
 'lines':[[l['name'],TREES.index(l['tree']),'#%06x'%l['colour']] for l in lines],
 'perks':[]}
for p in d['perks']:
    vals=[[v['label'] or '',UNITS.index(v['unit']),1 if v['adv'] else 0]+[num(x) for x in v['t']] for v in p['values']]
    out['perks'].append([p['id'],p['name'],TREES.index(p['tree']),LID.index(p['line']) if 'line' in p else -1,p['row'],p['cd'],p['desc'],vals,ICONS.get(p['id'],-1),RULES.get(p['id'],[])])
s=json.dumps(out,separators=(',',':'),ensure_ascii=False)
open('/mnt/project-files/perk-planner/perks.json','w').write(s)
print(len(s))
