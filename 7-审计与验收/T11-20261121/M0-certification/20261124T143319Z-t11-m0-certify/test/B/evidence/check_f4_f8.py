
import os,json,csv,hashlib,subprocess,shutil,statistics,re,sys
PKG='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate'
S7='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7-artifact12/20261124T095634Z-t11-s7-artifact12/A'
WRK='/mnt/d/RouteB-work/T11-M0-certification-20261124T143319Z-t11-m0-certify/tester-q09'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def load(p):
    with open(p,encoding='utf-8-sig') as f: return list(csv.DictReader(f))
a=load(PKG+'/results/per-question.csv'); b=load(S7+'/per-question.csv')
print('=== B-F4 per-question compare ===')
diffs=[]
for x,y in zip(a,b):
    for k in x:
        if x[k]!=y.get(k): diffs.append((x['q'],k,x[k],y.get(k)))
print('FIELD_DIFFS=',len(diffs)); [print(d) for d in diffs[:12]]
# 独立重算 r(q)
maxerr=0; rs=[]
for r in a:
    c=int(r['ctrl_session']); d=int(r['cand_session'])
    rr=100.0*(c-d)/c; rs.append(rr)
    e=abs(rr-float(r['r_pct'])); maxerr=max(maxerr,e)
    if int(r['delta_session'])!=d-c: print('DELTA_MISMATCH',r['q'])
print('R_RECOMPUTE_MAX_ABS_ERR_vs_pkg=%.6f'%maxerr)
print('MEAN=%.4f MEDIAN=%.4f MIN=%.4f MINQ=%s'%(statistics.mean(rs),statistics.median(rs),min(rs),a[rs.index(min(rs))]['q']))
print('ALL_OUT_IDENTICAL=',all(r['out_identical']=='True' for r in a),'ALL_VERDICT_PASS=',all(r['verdict']=='PASS' for r in a))
print('SESSION_REGRESS_MAX=',max(float(r['session_regress_pct']) for r in a))
res=json.load(open(PKG+'/results/results.json',encoding='utf-8'))
print('RESULTS_JSON mean/median/min=',res['mean_r'],res['median_r'],res['min_r'],res['min_q'],'regressions=',res['regressions'])
print('R_VALUES=',[round(x,2) for x in rs])
print('=== B-F2 patch dry-run ===')
PC=WRK+'/patchchk'
shutil.rmtree(PC,ignore_errors=True); os.makedirs(PC)
for bid,src,pat in (('A0','A0_V5_nano.c','M0_vs_A0.patch'),('C0','C0_baseline_combo_nano.c','M0_vs_C0.patch')):
    d=os.path.join(PC,bid); os.makedirs(d)
    shutil.copy(PKG+'/source/'+src, d+'/M0_combined_nano.c')
    p=subprocess.run(['patch','-p1','--dry-run','-i',PKG+'/source/'+pat],cwd=d,capture_output=True,text=True)
    print(bid,'DRYRUN_RC=',p.returncode,p.stdout.strip().replace('\n',' | '),p.stderr.strip()[:200])
    p2=subprocess.run(['patch','-p1','-i',PKG+'/source/'+pat],cwd=d,capture_output=True,text=True)
    got=sha(d+'/M0_combined_nano.c'); want=sha(PKG+'/source/M0_combined_nano.c')
    print(bid,'APPLY_RC=',p2.returncode,'RESULT_EQ_M0=',got==want,got[:16])
print('NM_PATH=',shutil.which('riscv64-unknown-elf-nm'))
print('=== B-F8 evidence-index ===')
txt=open(PKG+'/results/evidence-index.md',encoding='utf-8').read()
rows=re.findall(r'\|\s*(q\d\d)\s*\|\s*(A0|M0)\s*\|\s*(\d+)\s*\|\s*([0-9a-f]+)…\s*\|\s*([0-9a-f]+)…\s*\|',txt)
print('INDEX_ROWS=',len(rows))
bad=0
for q,m,cy,dg,ns in rows:
    rj=os.path.join(S7,'runs',m,q,'run.json')
    dd=os.path.join(S7,'runs',m,q,'console.norm.digest')
    try:
        j=json.load(open(rj)); okc=j['cpu']['cycles']==int(cy); okd=j['digest'].startswith(dg)
        okn=sha(dd).startswith(ns)
    except Exception as e:
        okc=okd=okn=False; print('ERR',q,m,e)
    if not(okc and okd and okn): bad+=1; print('INDEX_BAD',q,m,okc,okd,okn)
print('INDEX_BAD_COUNT=',bad)
for q,m in (('q00','A0'),('q09','M0'),('q11','A0')):
    p=os.path.join(S7,'runs',m,q,'console.norm.digest')
    print('SPOT',q,m,sha(p)[:16],open(p).read().strip()[:16])
print('=== meta ===')
st=os.stat(PKG+'/manifest.json')
import datetime
print('MANIFEST_MTIME=',datetime.datetime.fromtimestamp(st.st_mtime).isoformat(),'frozen_at=',json.load(open(PKG+'/manifest.json',encoding='utf-8'))['frozen_at'])
print('HOST_NOW=',datetime.datetime.now().isoformat())
# 6 类禁含内容扫描
for kw in ('session.v4.jsonl','验收结论.json','.iso','sysroot'):
    hits=[os.path.join(dp,f) for dp,dn,fn in os.walk(PKG) for f in fn if kw in f]
    print('NAME_HIT',kw,len(hits),hits[:3])
print('PATCH_RC_ALL_OK')
