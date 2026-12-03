# -*- coding: utf-8 -*-
import hashlib, os
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
rec = ROOT / "8-本轮实验/GPU压缩物理视图复核-20261108/recovered"
gen = ROOT / "8-本轮实验/GPU生成规则物理恢复-20261110/recovered"
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
genidx = {}
for p in gen.rglob("*"):
    if p.is_file():
        genidx[p.relative_to(gen).as_posix()] = (p.stat().st_size, p)
ok = bad = missing = 0
for p in sorted(rec.rglob("*")):
    if not p.is_file(): continue
    rel = p.relative_to(rec).as_posix()
    if rel not in genidx:
        print("MISSING-COUNTERPART", rel); missing += 1; continue
    size, q = genidx[rel]
    same = size == p.stat().st_size and sha(p) == sha(q)
    print(("SAME " if same else "DIFF ") + rel)
    ok += same; bad += (not same)
print("SAME", ok, "DIFF", bad, "MISSING", missing)
print("gen/recovered files:", len(genidx))
