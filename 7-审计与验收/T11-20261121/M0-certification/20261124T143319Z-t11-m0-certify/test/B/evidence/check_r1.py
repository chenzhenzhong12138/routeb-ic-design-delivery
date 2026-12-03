
import os,json,hashlib,glob,datetime
PKG='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate'
B='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
print('---OLD_MANIFEST_CANDIDATES---')
for dp,dn,fn in os.walk(B):
    if '.git' in dp: continue
    for f in fn:
        if 'manifest' in f.lower() and f.endswith('.json'):
            p=os.path.join(dp,f); print(os.path.relpath(p,B), os.path.getsize(p), datetime.datetime.fromtimestamp(os.path.getmtime(p)).isoformat())
man=json.load(open(PKG+'/manifest.json',encoding='utf-8'))
print('---NEW_MANIFEST---')
print('KEYS',list(man.keys()))
print('round=',man.get('round'),'frozen_at=',man.get('frozen_at'),'files_count=',man.get('files_count'),'expanded_bytes=',man.get('expanded_bytes'))
print('counts=',json.dumps({k:man.get(k) for k in ('onDisk','missing','extra','badsha','mismatch') if k in man},ensure_ascii=False))
print('repair=',json.dumps(man.get('repair'),ensure_ascii=False)[:600])
ent=man['files']; print('ENTRIES',len(ent))
declared={e['path']:e for e in ent}
tree={}
for dp,dn,fn in os.walk(PKG):
    for f in fn:
        p=os.path.join(dp,f); tree[os.path.relpath(p,PKG).replace('\\','/')]=p
missing=[r for r in declared if r not in tree]
bad=[]
for r,e in declared.items():
    if r in tree:
        d=sha(tree[r]); l=os.path.getsize(tree[r])
        if d!=e['sha256'] or int(e.get('bytes',l))!=l: bad.append((r,e['sha256'][:12],d[:12],e.get('bytes'),l))
extra=sorted(set(tree)-set(declared))
print('MY_RECOMPUTE missing=',len(missing),'badsha_or_bytes=',len(bad),bad[:5],'extra=',extra)
print('README_SHA=',sha(PKG+'/README.md'),'declared=',declared.get('README.md',{}).get('sha256'))
print('ENV_SHA=',sha(PKG+'/env/requirements.md'),'declared=',declared.get('env/requirements.md',{}).get('sha256'))
print('---MTIMES---')
ts=sorted(((datetime.datetime.fromtimestamp(os.path.getmtime(p)).isoformat(),r) for r,p in tree.items() if r!='manifest.json'),reverse=True)
for t,r in ts[:8]: print(t,r)
print('---WORDING---')
for re_ in (['README.md','env/requirements.md']):
    t=open(PKG+'/'+re_,encoding='utf-8').read()
    for i,l in enumerate(t.splitlines(),1):
        if any(k in l for k in ('riscv','DEFAULT_ARCH','硬编码','nm','工具链','题面','README 已声明','README §5')):
            print(re_,i,l.strip()[:260])
