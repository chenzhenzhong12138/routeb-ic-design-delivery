# -*- coding: utf-8 -*-
import hashlib, gzip
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
rec = ROOT / "8-本轮实验/GPU压缩物理视图复核-20261108/recovered"
def shabytes(b): return hashlib.sha256(b).hexdigest()
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
roots = [ROOT / "student-mini-v1-cpu-gpu/physical", ROOT / "6-源码引用/原始参考包/physical"]
targets = [
 ("physical/gpu/partition/q0_LL/block.v", "partition/q0_LL/block.v"),
 ("physical/gpu/partition/q1_LR/block.v", "partition/q1_LR/block.v"),
 ("physical/gpu/partition/q2_UL/block.v", "partition/q2_UL/block.v"),
 ("physical/gpu/partition/q3_UR/block.v", "partition/q3_UR/block.v"),
 ("physical/gpu/top/6_final.v", "top/6_final.v"),
 ("power/gpu/replay-top.v", "power/gpu/replay-top.v"),
]
for rel, sub in targets:
    p = rec / rel
    want = sha(p)
    found = []
    for r in roots:
        for cand in r.rglob(Path(sub).name + "*"):
            if cand.name.endswith(".gz"):
                try:
                    with gzip.open(cand, "rb") as f:
                        data = f.read()
                    if shabytes(data) == want: found.append((cand.relative_to(ROOT).as_posix(), "gunzip-equal"))
                except Exception as e:
                    pass
            elif cand.is_file() and cand.stat().st_size == p.stat().st_size and sha(cand) == want:
                found.append((cand.relative_to(ROOT).as_posix(), "raw-equal"))
    print(rel, "->", found if found else "NO-EQUAL-COPY")
