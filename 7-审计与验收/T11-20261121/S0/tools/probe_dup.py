# -*- coding: utf-8 -*-
import sys, os, hashlib
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
def sha(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()
gen = ROOT/"8-本轮实验/GPU生成规则物理恢复-20261110"
rec = ROOT/"8-本轮实验/GPU压缩物理视图复核-20261108/recovered"
idx = {}
for dp, dn, fn in os.walk(gen):
    for f in fn:
        p = Path(dp)/f
        idx.setdefault((f, p.stat().st_size), []).append(p)
for dp, dn, fn in os.walk(rec):
    for f in fn:
        p = Path(dp)/f
        key = (f, p.stat().st_size)
        cands = idx.get(key, [])
        rel = p.relative_to(rec).as_posix()
        if not cands:
            print("NO-CAND", rel); continue
        a = sha(p)
        hits = [c for c in cands if sha(c) == a]
        print(("SAME  " if hits else "DIFF  ") + rel + ("  <- " + str(hits[0].relative_to(ROOT)) if hits else ""))
print("--- gen tree top ---")
for p in sorted(gen.iterdir()): print(" ", p.name, "DIR" if p.is_dir() else "")
