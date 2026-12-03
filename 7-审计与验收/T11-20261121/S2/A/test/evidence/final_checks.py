# -*- coding: utf-8 -*-
import sys, os, json, hashlib, datetime
ROOT=sys.argv[1]
PKG=os.path.join(ROOT,"7-审计与验收","T11-20261121","S2","A")
def rd(p): return open(p,encoding="utf-8-sig",errors="replace").read()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()
m=rd(os.path.join(PKG,"controlled-method.md"))
print("########## R3: forbidden phrasing in controlled-method.md ##########")
for k in ["仅算术不同","指令流相同","指令中性","算术中性","完全等价","无差异"]:
    print("  %-8s count=%d" % (k, m.count(k)))
print("  contains '不是**中性的' or '不是' + 中性:", "不是" in m and "中性" in m)
for ln in m.splitlines():
    if "中性" in ln: print("   >>", ln.strip()[:170])

print("\n########## R1/R2: labels in method + manifest ##########")
for k in ["L1_fallback","L0","2.1242","1.0621","0.0066","precision_paired","precision_unpaired"]:
    print("  method.md %-18s count=%d" % (k, m.count(k)))
man=json.loads(rd(os.path.join(PKG,"candidate","manifest.json")))
print("  manifest.precision:", json.dumps(man["precision"],ensure_ascii=False))
print("  manifest.round =", man["round"], " status=", man["status"], " frozen=", man["frozen"])
print("  manifest.frozen_at =", man["frozen_at"])
print("  does_not_claim:", man["does_not_claim"])

print("\n########## D1: pairs.csv header ##########")
hdr=rd(os.path.join(PKG,"pairs.csv")).splitlines()[0].split(",")
print("  columns:", hdr)
print("  has ttft:", any("ttft" in c for c in hdr), " has decode:", any("decode" in c for c in hdr), " rows:", len(rd(os.path.join(PKG,'pairs.csv')).splitlines())-1)

print("\n########## F5: sealed anchor status.json ##########")
sp=os.path.join(ROOT,"8-本轮实验","nano-fixedrom-baseline-1794284177187099883","status.json")
st=json.loads(rd(sp))
def walk(o,pre=""):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,pre+"/"+k)
    else: yield (pre,o)
flat=dict(walk(st))
for k,v in flat.items():
    if any(x in k.lower() for x in ["session","cycle","digest","instruction","rom"]): print("   %s = %s" % (k,v))

print("\n########## E5: relay/** and WORKFLOW.md write window ##########")
run_start=datetime.datetime(2026,11,22,0,18,58).timestamp()
for p in [os.path.join(ROOT,"WORKFLOW.md")]+[os.path.join(ROOT,"relay",f) for f in os.listdir(os.path.join(ROOT,"relay"))]:
    if os.path.isfile(p):
        mt=os.path.getmtime(p); print("  %-40s mtime=%s newer_than_run_start=%s" % (os.path.relpath(p,ROOT), datetime.datetime.fromtimestamp(mt).strftime("%Y-%m-%dT%H:%M:%S"), mt>run_start))
n=0; newest=(0,"")
for dp,dn,fn in os.walk(os.path.join(ROOT,"relay")):
    for f in fn:
        fp=os.path.join(dp,f); m2=os.path.getmtime(fp); n+=1
        if m2>newest[0]: newest=(m2,os.path.relpath(fp,ROOT))
print("  relay files=%d newest=%s %s newer_than_run_start=%s" % (n, datetime.datetime.fromtimestamp(newest[0]).strftime("%Y-%m-%dT%H:%M:%S"), newest[1], newest[0]>run_start))
print("  WORKFLOW.md sha256 =", sha_file(os.path.join(ROOT,"WORKFLOW.md")))

print("\n########## _r0_voided archive ##########")
rdir=os.path.join(PKG,"_r0_voided")
print("  exists:", os.path.isdir(rdir), " entries:", sorted(os.listdir(rdir)))
print("  README head:", rd(os.path.join(rdir,"README.md")).splitlines()[0:6])
