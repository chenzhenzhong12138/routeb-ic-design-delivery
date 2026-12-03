# -*- coding: utf-8 -*-
import sys, os, json, hashlib, glob, csv, time
ROOT=sys.argv[1]
W=r"D:\RouteB-work\T11-20261121-S2"
S0=os.path.join(ROOT,"7-审计与验收","T11-20261121","S0")
PKG=os.path.join(ROOT,"7-审计与验收","T11-20261121","S2","A")
def sha_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()
def rd(p): return open(p,encoding="utf-8-sig",errors="replace").read()

print("########## E1: RTL unchanged ##########")
vm=json.loads(rd(os.path.join(S0,"variant-matrix.json")))
base_entry=[e for e in vm if e["dir"]=="nano-fixedrom-baseline-1794284177187099883"][0]
print("variant-matrix(baseline run) simv_sha256 =", base_entry["simv_sha256"], " vsim_sha256=", base_entry["vsim_sha256"])
anchor_rtl=os.path.join(ROOT,"8-本轮实验","nano-fixedrom-baseline-1794284177187099883","soc","gateware","sim.v")
print("anchor sim.v exists:", os.path.isfile(anchor_rtl), "sha=", sha_file(anchor_rtl) if os.path.isfile(anchor_rtl) else None)
print("  == variant-matrix?", os.path.isfile(anchor_rtl) and sha_file(anchor_rtl)==base_entry["simv_sha256"])
# build trees
print("\n build-tree sim.v SHA (must all equal anchor):")
vals={}
for b in ["V0","C1","A1","C2","A2","C3","A3","C4","A4","C5","A5","S0"]:
    p=os.path.join(W,"build",b,"gateware","sim.v")
    if not os.path.isfile(p):
        cand=glob.glob(os.path.join(W,"build",b,"**","sim.v"),recursive=True); p=cand[0] if cand else None
    vals[b]=sha_file(p) if p else "<missing:%s>"%p
    print("   %-3s %s  %s" % (b, vals[b][:20], p))
# all .v/.sv in a build vs baseline build
import fnmatch
def rtl_list(root):
    out={}
    for dp,dn,fn in os.walk(root):
        for f in fn:
            if f.endswith((".v",".sv")):
                fp=os.path.join(dp,f); out[os.path.relpath(fp,root)]=sha_file(fp)
    return out
base_rtl=rtl_list(os.path.join(W,"build","V0"))
print("\n .v/.sv files in build/V0:", len(base_rtl))
bad=[]
for b in ["C1","A1","C2","A2","C3","A3","C4","A4","C5","A5"]:
    rt=rtl_list(os.path.join(W,"build",b))
    diff={k for k in set(base_rtl)|set(rt) if base_rtl.get(k)!=rt.get(k)}
    if diff: bad.append((b,diff))
print(" builds with any .v/.sv diff vs V0:", bad if bad else "NONE (0/10)")

print("\n== consoles scanned for synth/place/route/STA tokens ==")
pat=["openroad","yosys","nextpnr","place","route","sta ","OpenSTA","vivado","quartus"]
for b in ["V0","C1","A1","C2","A2","C3","A3","C4","A4","C5","A5"]:
    t=rd(os.path.join(PKG,"runs",b,"console.log")).lower()
    hits={p:t.count(p) for p in pat if p in t}
    print("   %-3s hits=%s" % (b,hits))

print("\n########## E2: delivery footprint ##########")
def du(p):
    tot=0; n=0
    for dp,dn,fn in os.walk(p):
        for f in fn:
            fp=os.path.join(dp,f)
            try: tot+=os.path.getsize(fp); n+=1
            except OSError: pass
    return tot,n
S2=os.path.join(ROOT,"7-审计与验收","T11-20261121","S2")
tot,n=du(S2); print("S2/ recursive bytes=%d (=%.4f MiB) files=%d" % (tot, tot/1048576, n))
print("S2/work exists:", os.path.isdir(os.path.join(S2,"work")))
odirs=[dp for dp,dn,fn in os.walk(S2) if os.path.basename(dp)=="obj_dir"]
print("obj_dir dirs under S2:", odirs)
objs=[os.path.join(dp,f) for dp,dn,fn in os.walk(S2) for f in fn if f.endswith(".o")]
print(".o files under S2:", len(objs))

print("\n########## E3: sealed evidence untouched ##########")
cm=rd(os.path.join(S0,"COLD-MANIFEST.csv")).splitlines()
print("COLD-MANIFEST header:", cm[0][:200])
print("rows:", len(cm)-1)
print("row sample:", cm[1][:200] if len(cm)>1 else "")
