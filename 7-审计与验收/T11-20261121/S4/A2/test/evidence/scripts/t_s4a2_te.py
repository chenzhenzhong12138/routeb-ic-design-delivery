#!/usr/bin/env python3
import json,hashlib,os,glob,datetime,subprocess,re
DL='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
S4=DL+'/7-审计与验收/T11-20261121/S4'
COLD='/mnt/d/RouteB-cold/T11-20261121T0710Z/8-本轮实验'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
def mt(p): return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%dT%H:%M:%S')
P=lambda *a: print(*a)
P('=== TE1a cold store vs A images MANIFEST ===')
man=json.load(open(S4+'/A/images/MANIFEST.json',encoding='utf-8'))
for q in man['q']:
    if q['q'] not in ('q03','q07','q11'): continue
    for f in q['files']:
        if f['name'] not in ('sim_rom.init','sim_mem_2.init'): continue
        g=glob.glob(COLD+'/nano-fixedrom-frozen-combo-%d-*'%int(q['q'][1:]))[0]+'/soc/gateware/'+f['name']
        h=sha(g)
        P('%s|%s|size=%d|sha=%s|manifest_sha=%s|match=%s|mtime=%s'%(q['q'],f['name'],os.path.getsize(g),h[:16],f['sha256'][:16],h==f['sha256'],mt(g)))
P('=== TE1b S4/A frozen_evidence (3 of 9) ===')
am=json.load(open(S4+'/A/candidate/manifest.json',encoding='utf-8'))
for e in am['frozen_evidence'][:3]:
    p=S4+'/A/'+e['path']; h=sha(p)
    P('%s|sha=%s..|man=%s..|match=%s|mtime=%s'%(e['path'],h[:16],e['sha256'][:16],h==e['sha256'],mt(p)))
P('=== TE1b2 S4/A2 frozen_evidence (all 5) ===')
a2=json.load(open(S4+'/A2/candidate/manifest.json',encoding='utf-8'))
for e in a2['frozen_evidence']:
    p=S4+'/A2/'+e['path']; h=sha(p)
    P('%s|sha=%s..|man=%s..|match=%s|mtime=%s'%(e['path'],h[:16],e['sha256'][:16],h==e['sha256'],mt(p)))
P('=== TE1c S1..S3 zero-write sample (5 files) ===')
n=0
for s in ('S1','S2','S3'):
    d=DL+'/7-审计与验收/T11-20261121/'+s
    if not os.path.isdir(d): P(s,'missing'); continue
    for p in sorted(glob.glob(d+'/**/*',recursive=True)):
        if os.path.isfile(p) and n<5:
            P('%s|%s|size=%d|mtime=%s|sha=%s..'%(s,os.path.relpath(p,d),os.path.getsize(p),mt(p),sha(p)[:16])); n+=1
P('=== TE2 sv/v sample ===')
sv=[]
cands=[]
for base in (DL+'/student-mini-v1-cpu-gpu', DL+'/7-审计与验收', DL+'/8-本轮实验'):
    for p in glob.glob(base+'/**/*.sv',recursive=True)+glob.glob(base+'/**/*.v',recursive=True):
        cands.append(p)
P('sv_v_total_in_scanned_trees=%d'%len(cands))
for p in cands[:5]:
    P('%s|size=%d|mtime=%s|sha=%s..'%(p.replace(DL,'<DL>'),os.path.getsize(p),mt(p),sha(p)[:16]))
if len(cands)>=5:
    same=0
    for p in cands[:5]:
        # compare with cold-store counterpart of the same basename under frozen combo 0
        g=glob.glob(COLD+'/nano-fixedrom-frozen-combo-0-*/soc/gateware/'+os.path.basename(p))
        if g and sha(g[0])==sha(p): same+=1
    P('sv_v_matching_cold_counterpart=%d/5'%same)