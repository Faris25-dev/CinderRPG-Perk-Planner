import re, json, glob, sys
SRC='/tmp/dec2/bighatstudios/cinderextras/two/'
UNIT={"PERCENT":("%",0),"SECONDS":(" s",0),"TICKS":(" ticks",1),"BLOCKS":(" blocks",1),"TIMES":("x",0),"HEALTH":(" health",0),"MANA":(" mana",0),"FORTITUDE":(" fortitude",0),"DAMAGE":(" damage",0),"BUILDUP":(" build-up",0),"STACKS":(" stacks",1),"HITS":(" hits",1),"COUNT":("",0),"HEARTS":(" hearts",1),"DEGREES":(" degrees",1)}
def number(v):
    if v==round(v): return str(int(round(v)))
    return ('%.2f'%v).rstrip('0').rstrip('.')
def ufmt(u,v):
    s,pl=UNIT[u]; return number(v)+(s[:-1] if pl and v==1 else s)
allsrc={f:open(f).read() for f in glob.glob(SRC+'*.java')}
eff=allsrc[SRC+'PerkEffects.java']
def split_args(s):
    out=[];d=0;cur='';q=False;e=False
    for ch in s:
        if q:
            cur+=ch
            if e:e=False
            elif ch=='\\':e=True
            elif ch=='"':q=False
            continue
        if ch=='"':q=True;cur+=ch;continue
        if ch in '([{':d+=1
        if ch in ')]}':d-=1
        if ch==',' and d==0:out.append(cur.strip());cur='';continue
        cur+=ch
    if cur.strip():out.append(cur.strip())
    return out
def match_paren(s,i):
    d=0;q=False;e=False
    for j in range(i,len(s)):
        ch=s[j]
        if q:
            if e:e=False
            elif ch=='\\':e=True
            elif ch=='"':q=False
            continue
        if ch=='"':q=True;continue
        if ch=='(':d+=1
        elif ch==')':
            d-=1
            if d==0:return j
    return -1
def method_literal(name):
    m=re.search(r'static String '+re.escape(name)+r'\(\)\s*\{\s*return (.*?);\s*\}',eff,re.S)
    return evals(m.group(1)) if m else None
def evals(expr):
    parts=split_plus(expr.strip());out=''
    for p in parts:
        p=p.strip()
        while p.startswith('(') and match_paren(p,0)==len(p)-1: p=p[1:-1].strip()
        if p.startswith('"'): out+=json.loads(p); continue
        m=re.match(r'Perk\.Unit\.([A-Z]+)\.format\(([-0-9.]+)f?\)$',p)
        if m: out+=ufmt(m.group(1),float(m.group(2)));continue
        m=re.match(r'Perk\.Unit\.number\(([-0-9.]+)f?\)$',p)
        if m: out+=number(float(m.group(1)));continue
        m=re.match(r'PerkEffects\.([a-zA-Z]+)\(\)$',p)
        if m:
            r=method_literal(m.group(1))
            if r is None: return None
            out+=r;continue
        if re.match(r'^-?[0-9]+$',p): out+=p;continue
        return None
    return out
def split_plus(s):
    out=[];d=0;cur='';q=False;e=False
    for ch in s:
        if q:
            cur+=ch
            if e:e=False
            elif ch=='\\':e=True
            elif ch=='"':q=False
            continue
        if ch=='"':q=True;cur+=ch;continue
        if ch in '([':d+=1
        if ch in ')]':d-=1
        if ch=='+' and d==0:out.append(cur);cur='';continue
        cur+=ch
    out.append(cur);return out
def unit_of(tok,src):
    m=re.match(r'Perk\.Unit\.([A-Z]+)$',tok)
    if m:return m.group(1)
    m=re.search(r'Perk\.Unit '+re.escape(tok)+r' = Perk\.Unit\.([A-Z]+);',src)
    return m.group(1) if m else None
res={}
for f,src in allsrc.items():
    for m in re.finditer(r'PerkDetails\.of\(Perk\.([A-Z_0-9]+)\)',src):
        pid=m.group(1).lower();i=m.end();items=res.setdefault(pid,[])
        while i<len(src) and src[i]=='.':
            mm=re.match(r'\.([a-zA-Z]+)\(',src[i:])
            if not mm:break
            name=mm.group(1);ps=i+mm.end()-1;pe=match_paren(src,ps)
            args=split_args(src[ps+1:pe]);i=pe+1
            if name=='rule' and args:
                t=evals(args[0])
                if t:items.append(['r',t])
            elif name=='fact' and len(args)==3:
                l=evals(args[1]);t=evals(args[2])
                if l and t:items.append(['f',l,t,1 if 'ADVANCED' in args[0] else 0])
            elif name in('advanced','basic') and len(args)>=3:
                l=evals(args[0]);u=unit_of(args[1],src)
                try: nums=[float(a.rstrip('f')) for a in args[2:]]
                except: nums=None
                if l and u and nums:items.append(['f',l,' / '.join(ufmt(u,n) for n in nums),1 if name=='advanced' else 0])
res={k:v for k,v in res.items() if v}
print(len(res),sum(len(v) for v in res.values()),file=sys.stderr)
json.dump(res,open('/tmp/build/rules.json','w'),ensure_ascii=False,indent=0)
