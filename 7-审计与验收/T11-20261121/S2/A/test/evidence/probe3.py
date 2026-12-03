# -*- coding: utf-8 -*-
import sys, os, json, hashlib, glob, datetime
ROOT=sys.argv[1]; W=r"D:\RouteB-work\T11-20261121-S2"
S0=os.path.join(ROOT,"7-审计与验收","T11-20261121","S0")
def rd(p): return open(p,encoding="utf-8-sig",errors="replace").read()
for f in ["audit-before.json","audit-compare.json","verify-result.json"]:
    p=os.path.join(S0,f)
    print("===== %s (%d bytes) =====" % (f, os.path.getsize(p)))
    print(rd(p)[:1200])
    print()
print("== work_root report/ ==", os.listdir(os.path.join(W,"report")))
print("== work_root runs/V0 ==", os.listdir(os.path.join(W,"runs","V0"))[:30])
print("== work_root runs listing keys ==", os.listdir(os.path.join(W,"runs")))
print("== chain/ ==", os.listdir(os.path.join(W,"chain"))[:20])
print("== tools/ ==", os.listdir(os.path.join(W,"tools"))[:30])
print("== preflight/ ==", os.listdir(os.path.join(W,"preflight"))[:20])
print("\n== any file under work_root containing 'pre_pgrep=' with digits ==")
cnt=0
for dp,dn,fn in os.walk(W):
    for f in fn:
        if f.endswith((".log",".txt",".out")):
            fp=os.path.join(dp,f)
            try: t=open(fp,encoding="utf-8",errors="replace").read()
            except OSError: continue
            for ln in t.splitlines():
                if ("pgrep" in ln and any(ch.isdigit() for ch in ln)):
                    print("  %s :: %s" % (os.path.relpath(fp,W), ln.strip()[:160])); cnt+=1
print("count=",cnt)
