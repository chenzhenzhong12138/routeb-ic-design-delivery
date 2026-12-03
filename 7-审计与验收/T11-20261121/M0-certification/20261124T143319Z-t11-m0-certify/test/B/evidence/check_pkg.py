
import os, json, hashlib, csv, sys, re
PKG='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate'
S7='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7-artifact12/20261124T095634Z-t11-s7-artifact12/A'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
files=[]
for dp,dn,fn in os.walk(PKG):
    for f in fn:
        p=os.path.join(dp,f); files.append((os.path.relpath(p,PKG).replace('\\','/'), os.path.getsize(p)))
files.sort()
print('FILE_COUNT=',len(files))
tot=sum(s for _,s in files)
print('TOTAL_BYTES=',tot,'TOTAL_MIB=%.2f'%(tot/1048576))
print('---FN_LIST---')
for r,s in files: print('%9d %s'%(s,r))
print('---MANIFEST---')
man=json.load(open(os.path.join(PKG,'manifest.json'),encoding='utf-8'))
print('MANIFEST_TOP_KEYS=',list(man.keys()))
print('FROZEN_AT=',man.get('frozen_at'),'NO_RUNNING=',man.get('no_running_processes'))
ent=man.get('files') or man.get('entries') or []
print('MANIFEST_ENTRIES=',len(ent),'SAMPLE=',json.dumps(ent[0],ensure_ascii=False)[:300])
tree={r:s for r,s in files}
declared={}
missing=[];badsha=[];badlen=[]
for e in ent:
    rel=e.get('path') or e.get('rel') or e.get('name')
    rel=rel.replace('\\','/')
    declared[rel]=e
    p=os.path.join(PKG,rel.replace('/',os.sep))
    if not os.path.exists(p): missing.append(rel); continue
    d=sha(p); ln=os.path.getsize(p)
    if e.get('sha256') and d!=e['sha256']: badsha.append((rel,e['sha256'],d))
    bl=e.get('bytes',e.get('size'))
    if bl is not None and int(bl)!=ln: badlen.append((rel,bl,ln))
extra=sorted(set(tree)-set(declared))
print('MISSING=',len(missing),missing[:10])
print('BADSHA=',len(badsha),badsha[:5])
print('BADLEN=',len(badlen),badlen[:5])
print('EXTRA=',len(extra),extra[:10])
print('---SUSPICIOUS---')
sus=[r for r,s in files if r.endswith(('.o','.d')) or ('8-本轮实验' in r) or ('T11-S7' in r) or ('__pycache__' in r) or ('/iso/' in r) or r.startswith('iso') or ('gcc' in r.lower()) or ('sysroot' in r.lower()) or ('wsl' in r.lower())]
print('SUSPECT_PATHS=',len(sus),sus[:20])
hits={}
for r,s in files:
    if r.endswith(('.py','.sh','.md','.json','.txt','.csv')):
        try: t=open(os.path.join(PKG,r),encoding='utf-8',errors='replace').read()
        except Exception: continue
        for kw in ('T11-S7','验收结论','正式晋升','全项目通过','完成度','8-本轮实验'):
            if kw in t: hits.setdefault(kw,[]).append(r)
for k,v in hits.items(): print('KW',k,'=>',v[:12])
print('---DECLARE_DEFAULT_ARCH---')
for r,s in files:
    if r.endswith(('.py','.md')):
        t=open(os.path.join(PKG,r),encoding='utf-8',errors='replace').read()
        if 'DEFAULT_ARCH' in t or '硬编码' in t or '8-本轮实验' in t: print('ARCH_MENTION',r)
print('---PER_QUESTION---')
def load(p):
    with open(p,encoding='utf-8-sig') as f: return list(csv.DictReader(f))
a=load(os.path.join(PKG,'results/per-question.csv'))
b=load(os.path.join(S7,'per-question.csv'))
print('PKG_HEADER=',list(a[0].keys()))
print('S7_HEADER=',list(b[0].keys()))
print('ROWS pkg=',len(a),'s7=',len(b))
print('PKG_ROW0=',json.dumps(a[0],ensure_ascii=False))
print('S7_ROW0=',json.dumps(b[0],ensure_ascii=False))
