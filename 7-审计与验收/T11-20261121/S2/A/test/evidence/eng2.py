# -*- coding: utf-8 -*-
import sys, os, json, hashlib, glob, csv, datetime
ROOT=sys.argv[1]; W=r"D:\RouteB-work\T11-20261121-S2"
S0=os.path.join(ROOT,"7-审计与验收","T11-20261121","S0")
S2=os.path.join(ROOT,"7-审计与验收","T11-20261121","S2")
PKG=os.path.join(S2,"A")
def sha_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for c in iter(lambda: f.read(1<<20), b""): h.update(c)
    return h.hexdigest()
def du(p):
    tot=0;n=0
    for dp,dn,fn in os.walk(p):
        for f in fn:
            try: tot+=os.path.getsize(os.path.join(dp,f)); n+=1
            except OSError: pass
    return tot,n

print("########## E2: footprint split ##########")
a=du(S2); b=du(os.path.join(PKG,"test"))
print("S2 total      = %d bytes (%.4f MiB) files=%d" % (a[0],a[0]/1048576,a[1]))
print("S2/A/test (my) = %d bytes files=%d" % (b[0],b[1]))
print("S2 excl. test  = %d bytes (%.4f MiB) files=%d   <-- compare manifest delivery_S2=209830" % (a[0]-b[0],(a[0]-b[0])/1048576,a[1]-b[1]))
print("threshold 20 MiB: total<=20MiB =", a[0] <= 20*1048576)

print("\n########## E3: sealed evidence SHA spot-check (COLD-MANIFEST) ##########")
rows=list(csv.DictReader(open(os.path.join(S0,"COLD-MANIFEST.csv"),encoding="utf-8-sig")))
print("rows:",len(rows))
idx=[0,5000,20000,35000,50000]
for i in idx:
    r=rows[i]; p=os.path.join(ROOT,r["path"])
    if not os.path.isfile(p): print("  [%d] MISSING %s" % (i,r["path"])); continue
    got_sz=os.path.getsize(p); got=sha_file(p)
    print("  [%d] %s\n       expect bytes=%s sha=%s\n       got    bytes=%d sha=%s  match=%s" % (i,r["path"][:90],r["bytes"],r["sha256"][:16],got_sz,got[:16], (str(got_sz)==r["bytes"] and got==r["sha256"])))

print("\n== RTL (.v/.sv) spot-check inside 8-本轮实验 ==")
rtl=[r for r in rows if r["path"].endswith((".v",".sv"))]
print("rtl rows in cold manifest:", len(rtl))
for r in rtl[:6]:
    p=os.path.join(ROOT,r["path"])
    if os.path.isfile(p):
        got=sha_file(p); print("  %-95s current==recorded: %s" % (r["path"][:95], got==r["sha256"]))
    else: print("  %-95s MISSING" % r["path"][:95])

print("\n== 验收结论.json search ==")
hits=[]
for top in ["7-审计与验收","5-技术报告","00-教师审阅","student-mini-v1-cpu-gpu"]:
    for dp,dn,fn in os.walk(os.path.join(ROOT,top)):
        for f in fn:
            if f=="验收结论.json" or f.endswith("验收结论.json"):
                hits.append(os.path.join(dp,f))
print("hits:", hits if hits else "NONE (0)")

print("\n== HTML mtimes ==")
freeze=datetime.datetime(2026,11,22,1,45,22).timestamp()
out=[]
for top in ["5-技术报告","00-教师审阅","7-审计与验收"]:
    for dp,dn,fn in os.walk(os.path.join(ROOT,top)):
        for f in fn:
            if f.lower().endswith((".html",".htm")):
                fp=os.path.join(dp,f); m=os.path.getmtime(fp)
                out.append((m,os.path.relpath(fp,ROOT)))
out.sort(reverse=True)
print("html files:",len(out))
for m,p in out[:6]:
    print("   %s  %s  %s" % (datetime.datetime.fromtimestamp(m).strftime("%Y-%m-%dT%H:%M:%S"), "NEWER_THAN_FREEZE" if m>freeze else "older", p[:100]))

print("\n########## E4: single-instance evidence ##########")
hits=[]
for dp,dn,fn in os.walk(W):
    for f in fn:
        if f.endswith((".log",".txt",".sh",".md",".json",".ps1")):
            fp=os.path.join(dp,f)
            try: t=open(fp,encoding="utf-8",errors="replace").read()
            except OSError: continue
            if "pgrep" in t or "pkill" in t:
                for ln in t.splitlines():
                    if "pgrep" in ln or "pkill" in ln:
                        hits.append((os.path.relpath(fp,W),ln.strip()[:150]))
print("pgrep/pkill mentions in work_root:", len(hits))
for h in hits[:15]: print("   %s :: %s" % h)
print("\n== Vsim-named processes logged (runs dir listing) ==")
print(sorted(os.listdir(os.path.join(W,"runs")))[:20])
