import re, json, sys
src = open('/tmp/dec/bighatstudios/cinderextras/two/Perk.java').read()
desc_src = open('/tmp/dec/bighatstudios/cinderextras/two/PerkDescriptions.java').read()
lines = [l for l in src.split('\n') if re.match(r'^    [A-Z_0-9]+\(', l)]
def parse_args(s):
    out=[];depth=0;cur='';q=False;esc=False
    for ch in s:
        if q:
            cur+=ch
            if esc: esc=False
            elif ch=='\\': esc=True
            elif ch=='"': q=False
            continue
        if ch=='"': q=True; cur+=ch; continue
        if ch=='(': depth+=1
        if ch==')': depth-=1
        if ch==',' and depth==0: out.append(cur.strip()); cur=''; continue
        cur+=ch
    if cur.strip(): out.append(cur.strip())
    return out
perks=[]
for l in lines:
    m=re.match(r'^    ([A-Z_0-9]+)\((.*)\)[,;]\s*$', l)
    if not m: print("NOMATCH",l[:100],file=sys.stderr); continue
    name, rest = m.groups()
    a=parse_args(rest)
    owner=a[0]; row=int(a[1]); disp=json.loads(a[2]); cd=int(a[3])
    vals=[]
    for v in a[4:]:
        if v.startswith("new Values"): continue
        vm=re.match(r'Perk\.(v|adv)\((.*)\)$', v)
        va=parse_args(vm.group(2))
        if va and va[0].startswith('"'):
            label=json.loads(va[0]); unit=va[1].split('.')[1]; nums=[float(x.rstrip('f')) for x in va[2:]]
        else:
            label=None; unit='COUNT'; nums=[float(x.rstrip('f')) for x in va]
        vals.append({'label':label,'unit':unit,'adv':vm.group(1)=='adv','t':nums})
    kind, oname = owner.split('.')
    perks.append({'id':name.lower(),'enum':name,'tree' if kind=='Tree' else 'line':oname,'row':row,'name':disp,'cd':cd,'values':vals})
descs={}
for m in re.finditer(r'PerkDescriptions\.d\(Perk\.([A-Z_0-9]+), ("(?:[^"\\]|\\.)*")\);', desc_src):
    descs[m.group(1)]=json.loads(m.group(2))
lt = dict(re.findall(r'^        ([A-Z_]+)\(Tree\.([A-Z_]+), "', src, re.M))
lname = dict(re.findall(r'^        ([A-Z_]+)\(Tree\.[A-Z_]+, "([^"]+)"', src, re.M))
lcol = dict(re.findall(r'^        ([A-Z_]+)\(Tree\.[A-Z_]+, "[^"]+", (\d+)\)', src, re.M))
for p in perks:
    p['desc']=descs.get(p['enum'],'')
    if 'line' in p: p['tree']=lt[p['line']]
print(len(perks), sum(1 for p in perks if p['desc']), file=sys.stderr)
json.dump({'perks':perks,'lines':[{'id':k,'tree':lt[k],'name':lname[k],'colour':int(lcol[k])} for k in lt]}, open('/tmp/build/perks_raw.json','w'), indent=1)
