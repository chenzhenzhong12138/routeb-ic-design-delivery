# -*- coding: utf-8 -*-
"""S0 第二批冷存：只移「SHA 等价的重复副本」与「解压工作副本」，不动唯一证据。"""
import gzip, hashlib, json
from pathlib import Path
from collections import defaultdict

ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
S0 = ROOT / "7-审计与验收/T11-20261121/S0"
trace = json.loads(Path(r"C:\Users\czz\AppData\Local\Temp\t11s0\audit-access-trace.json").read_text(encoding="utf-8"))
bound = {str(Path(p).resolve()).lower() for p in trace["opened"]}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

plan = []
# A) 参考包里的 physical / power：与 student-mini-v1-cpu-gpu 侧逐字节重复
for sub in ("physical", "power"):
    for p in (ROOT / "6-源码引用/原始参考包" / sub).rglob("*"):
        if p.is_file():
            plan.append((p, "REF_DUP_" + sub.upper(), "与 student-mini-v1-cpu-gpu/%s 同名文件逐字节相同" % sub))

# B) 解压工作副本：与保留的 .gz 解压后相同
inputs = ROOT / "8-本轮实验/GPU生成规则物理恢复-20261110/inputs"
for p in inputs.rglob("*"):
    if not p.is_file():
        continue
    rel = p.relative_to(inputs)
    cand = [ROOT / "student-mini-v1-cpu-gpu/physical" / rel, ROOT / "student-mini-v1-cpu-gpu" / rel,
            ROOT / "student-mini-v1-cpu-gpu/physical/gpu" / rel]
    hit = None
    want = sha(p)
    for c in cand:
        gz = c.with_name(c.name + ".gz")
        if gz.exists():
            with gzip.open(gz, "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() == want:
                    hit = gz; break
    if hit is not None:
        plan.append((p, "DUP_DECOMPRESSED", "与 %s 解压后逐字节相同" % hit.relative_to(ROOT).as_posix()))
    else:
        print("UNVERIFIED (keep):", rel.as_posix())

# C) 重复 Vsim：同 SHA 只留 1 份（审计绑定的全部保留）
vsims = [p for p in ROOT.rglob("*") if p.is_file() and p.name.lower() in ("vsim", "vsim.exe")]
by_sha = defaultdict(list)
for p in vsims:
    by_sha[sha(p)].append(p)
for digest, group in by_sha.items():
    group.sort(key=lambda x: (x.as_posix().count("/"), len(x.as_posix())))
    kept_one = False
    for p in group:
        if str(p.resolve()).lower() in bound:
            continue
        if not kept_one:
            kept_one = True
            continue
        plan.append((p, "DUP_SIM_BINARY", "同一编译二进制 SHA %s… 的重复副本（已保留一份）" % digest[:12]))

seen = set(); rows = []
for p, cat, why in plan:
    if p in seen: continue
    seen.add(p)
    rows.append({"path": p.relative_to(ROOT).as_posix(), "bytes": p.stat().st_size, "category": cat, "reason": why})
from collections import Counter
c = Counter(); b = Counter()
for r in rows:
    c[r["category"]] += 1; b[r["category"]] += r["bytes"]
for k in b:
    print(f"{k:20} {c[k]:6d} f {b[k]:15,d} B {b[k]/2**30:7.3f} GiB")
total = sum(r["bytes"] for r in rows)
print(f"TOTAL {len(rows):6d} f {total:15,d} B {total/2**30:7.3f} GiB")
(S0 / "cut-plan-v2.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
