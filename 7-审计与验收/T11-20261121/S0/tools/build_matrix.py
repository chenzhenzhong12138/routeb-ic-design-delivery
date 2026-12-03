# -*- coding: utf-8 -*-
"""生成 S0/variant-matrix.json 与 HARDWARE-UNCHANGED.md 的数据部分。"""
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

def lines(p):
    return p.read_text(encoding="utf-8", errors="replace").splitlines()

base_c = BASE / "student_mini_native_nano.c"
base_v = BASE / "soc/gateware/sim.v"
bc, bv = lines(base_c), lines(base_v)

rows = []
for d in sorted(EXP.glob("nano-fixedrom-*")):
    c = d / "student_mini_native_nano.c"
    v = d / "soc/gateware/sim.v"
    vs = d / "soc/gateware/obj_dir/Vsim"
    row = {"dir": d.name}
    if c.exists():
        cc = lines(c)
        diff = [l for l in difflib.unified_diff(bc, cc, lineterm="", n=0) if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
        row["c_sha256"] = sha(c)
        row["c_add"] = sum(1 for l in diff if l.startswith("+"))
        row["c_del"] = sum(1 for l in diff if l.startswith("-"))
        row["c_changed"] = row["c_add"] + row["c_del"]
    if v.exists():
        vv = lines(v)
        dv = [l for l in difflib.unified_diff(bv, vv, lineterm="", n=0) if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
        row["simv_sha256"] = sha(v)
        row["simv_changed_lines"] = len(dv)
        row["simv_extra"] = [x for x in dv if not ("Date" in x or "Auto-Generated" in x or x.strip() in ("+", "-"))]
    if vs.exists():
        row["vsim_sha256"] = sha(vs)
        row["vsim_bytes"] = vs.stat().st_size
    rows.append(row)

print(json.dumps(rows, ensure_ascii=False, indent=1))
(ROOT / "7-审计与验收/T11-20261121/S0/variant-matrix.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
vs = [r["vsim_sha256"] for r in rows if "vsim_sha256" in r]
print("Vsim dirs:", len(vs), "unique:", set(vs))
print("simv extras:", [(r["dir"], r["simv_extra"]) for r in rows if r.get("simv_extra")])
