# -*- coding: utf-8 -*-
import sys, os, json, hashlib, datetime
ROOT=sys.argv[1]; W=r"D:\RouteB-work\T11-20261121-S2"
S0=os.path.join(ROOT,"7-审计与验收","T11-20261121","S0")
def sha_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()
def rd(p): return open(p,encoding="utf-8-sig",errors="replace").read()
ANCHOR_SIMV="b3681c8512b3c9d1c1703d50c1bce40fae7e076a5e4d714b5a7d1790ba290d14"
print("########## E1: sim.v in every run dir vs S0 baseline ##########")
for b in ["preflight","V0","C1","A1","C2","A2","C3","A3","C4","A4","C5","A5"]:
    p=os.path.join(W,"runs",b,"sim.v")
    if not os.path.isfile(p):
        print("  %-10s <missing>"%b); continue
    s=sha_file(p); print("  %-10s sha=%s equal_anchor=%s" % (b,s[:20],s==ANCHOR_SIMV))
print("\n  modules dirs:", [d for d in os.listdir(os.path.join(W,"runs","V0","modules"))][:6] if os.path.isdir(os.path.join(W,"runs","V0","modules")) else None)

print("\n########## E4: run chronology (serialization) ##########")
ts=[]
for b in ["preflight","V0","C1","A1","C2","A2","C3","A3","C4","A4","C5","A5"]:
    p=os.path.join(W,"runs",b,"console.log")
    if os.path.isfile(p): ts.append((os.path.getmtime(p),b))
ts.sort()
prev=None
for m,b in ts:
    gap = "start" if prev is None else "%+.1fs"%(m-prev)
    print("  %s  %s  gap_from_prev=%s" % (datetime.datetime.fromtimestamp(m).strftime("%H:%M:%S"),b,gap))
    prev=m
print("  console mtimes strictly increasing:", all(ts[i][0] < ts[i+1][0] for i in range(len(ts)-1)))

print("\n########## E3: write-window scan on sealed trees ##########")
cut=datetime.datetime(2026,11,22,0,0,0).timestamp()
for top in ["8-本轮实验","student-mini-v1-cpu-gpu"]:
    n=0; new=[]
    for dp,dn,fn in os.walk(os.path.join(ROOT,top)):
        for f in fn:
            fp=os.path.join(dp,f)
            try: m=os.path.getmtime(fp)
            except OSError: continue
            n+=1
            if m>cut: new.append((datetime.datetime.fromtimestamp(m).strftime("%Y-%m-%dT%H:%M:%S"),os.path.relpath(fp,ROOT)))
    new.sort(reverse=True)
    print("  %s: files=%d newer_than_2026-11-22T00:00=%d" % (top,n,len(new)))
    for x in new[:10]: print("      ",x)

print("\n########## E3: SHA sample vs S0 verify-result.json records ##########")
vr=json.loads(rd(os.path.join(S0,"verify-result.json")))
rows=vr.get("evidence",{}).get("cpu_rows",[])
print("  cpu_rows with expected sha:",len(rows))
cnt=0
for r in rows:
    if "path" in r and "expected" in r:
        p=os.path.join(ROOT,r["path"])
        if os.path.isfile(p):
            got=sha_file(p); print("  %-80s match=%s" % (r["path"][:80], got==r["expected"])); cnt+=1
        if cnt>=5: break
print("  sampled:",cnt)
