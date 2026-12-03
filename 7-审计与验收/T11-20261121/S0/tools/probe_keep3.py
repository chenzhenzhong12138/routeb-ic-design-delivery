# -*- coding: utf-8 -*-
import sys, os, hashlib
from pathlib import Path
sys.path.insert(0, r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\S0\\tools")
import classify as C
ROOT = C.ROOT
def dsize(rel):
    p = ROOT / rel
    t = n = 0
    for dp, dn, fn in os.walk(p):
        for f in fn:
            try:
                t += (Path(dp)/f).stat().st_size; n += 1
            except OSError: pass
    return n, t
for rel in ["student-mini-v1-cpu-gpu/sources/.venv", "student-mini-v1-cpu-gpu/sources/build",
            "student-mini-v1-cpu-gpu/physical", "6-源码引用/原始参考包", "9-GPU复现/vortex",
            "8-本轮实验/GPU生成规则物理恢复-20261110", "student-mini-v1-cpu-gpu/power"]:
    n, t = dsize(rel)
    print(f"{n:7d} f {t:15,d} B {t/2**30:8.3f} GiB  {rel}")
def sha(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()
print("== duplicate check: 复核 recovered vs 生成规则 inputs ==")
rec = ROOT/"8-本轮实验/GPU压缩物理视图复核-20261108/recovered"
gen = ROOT/"8-本轮实验/GPU生成规则物理恢复-20261110/inputs"
for dp, dn, fn in os.walk(rec):
    for f in fn:
        p = Path(dp)/f
        rel = p.relative_to(rec)
        q = gen/rel
        if q.exists() and q.stat().st_size == p.stat().st_size:
            a, b = sha(p), sha(q)
            print(("SAME " if a==b else "DIFF ") + str(rel) + " " + a[:16])
        else:
            print("NOGEN " + str(rel))
