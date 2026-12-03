# -*- coding: utf-8 -*-
import json
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
trace = json.loads(Path(r"C:\Users\czz\AppData\Local\Temp\t11s0\audit-access-trace.json").read_text(encoding="utf-8"))
bound = {str(Path(p).resolve()).lower(): True for p in trace["opened"]}
tests = [
 "8-本轮实验/GPU新FF标准单元映射-20261110-v2/generic-checkpoint.il",
 "8-本轮实验/GPU新FF标准单元映射-20261110-v2/ff-mapped.v",
 "6-源码引用/原始参考包/physical/gpu/vortex_physical_top_q0/6_final.spef.gz",
 "8-本轮实验/GPU生成规则物理恢复-20261110/inputs/vortex_physical_top_q0/6_final.v",
 "docs/routeb/课程要求快照.html",
 "8-本轮实验/GPU新FF标准单元映射-20261110/synthesis.log",
 "8-本轮实验/全100案例双后端-20261104T134332Z/gpu-simx/official-results.json",
]
for t in tests:
    p = (ROOT / t).resolve()
    print(("BOUND  " if str(p).lower() in bound else "free   ") + t)
# 目录级：physical/power 与 student-mini 侧是否同名同 SHA
import hashlib
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
for sub in ("physical", "power"):
    A = ROOT / "6-源码引用/原始参考包" / sub
    B = ROOT / "student-mini-v1-cpu-gpu" / sub
    na = nb = same = diff = only = 0
    for p in A.rglob("*"):
        if not p.is_file(): continue
        na += 1
        rel = p.relative_to(A)
        q = B / rel
        if not q.exists():
            only += 1; continue
        if sha(p) == sha(q): same += 1
        else: diff += 1
    print(f"{sub}: A={na} same={same} diff={diff} missing_in_B={only}")
