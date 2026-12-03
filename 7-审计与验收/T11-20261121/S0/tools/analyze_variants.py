# -*- coding: utf-8 -*-
import hashlib, json, difflib
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
EXP = ROOT / "8-本轮实验"
BASE = EXP / "nano-fixedrom-baseline-1794284177187099883"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def read(p):
    return p.read_text(encoding="utf-8", errors="replace").splitlines()

base_c = BASE / "student_mini_native_nano.c"
base_v = BASE / "soc/gateware/sim.v"
print("baseline .c sha", sha(base_c))
print("baseline sim.v sha", sha(base_v))

rows = []
for d in sorted(EXP.glob("nano-fixedrom-*")):
    c = d / "student_mini_native_nano.c"
    v = d / "soc/gateware/sim.v"
    row = {"dir": d.name, "c_sha": sha(c) if c.exists() else None,
           "v_sha": sha(v) if v.exists() else None}
    if c.exists():
        a, b = read(base_c), read(c)
        diff = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
        row["c_diff_lines"] = len(diff)
        row["c_diff"] = diff
    if v.exists():
        a, b = read(base_v), read(v)
        dv = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
        row["v_diff_lines"] = len(dv)
        row["v_diff_sample"] = dv[:6]
    rows.append(row)

print(json.dumps([{k: v for k, v in r.items() if k not in ("c_diff",)} for r in rows], ensure_ascii=False, indent=1))
print("=== stride_rne15 .c diff ===")
for r in rows:
    if r["dir"].startswith("nano-fixedrom-final-stride_rne15"):
        print("\n".join(r["c_diff"]))
print("=== sim.v diff (stride_rne15) sample ===")
for r in rows:
    if r["dir"].startswith("nano-fixedrom-final-stride_rne15"):
        print("\n".join(r["v_diff_sample"]))
