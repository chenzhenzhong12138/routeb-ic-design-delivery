# -*- coding: utf-8 -*-
import json
from collections import Counter
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
S0 = ROOT / "7-审计与验收/T11-20261121/S0"
plan = json.loads((S0 / "package-plan.json").read_text(encoding="utf-8"))
sel = plan["selected_files"]
trace = json.loads(Path(r"C:\Users\czz\AppData\Local\Temp\t11s0\audit-access-trace.json").read_text(encoding="utf-8"))
bound = {str(Path(p).resolve()).lower() for p in trace["opened"]}

rows = []
for r in sel:
    p = (ROOT / r["path"]).resolve()
    r["bound"] = str(p).lower() in bound
    rows.append(r)

free = [r for r in rows if not r["bound"]]
print("selected %d files %.3f GiB | audit-bound %d files %.3f GiB | free %.3f GiB" % (
    len(rows), sum(r["bytes"] for r in rows)/2**30,
    sum(1 for r in rows if r["bound"]), sum(r["bytes"] for r in rows if r["bound"])/2**30,
    sum(r["bytes"] for r in free)/2**30))

# 非绑定文件按目录聚合（取前两级/三级）
agg = Counter()
for r in sorted(free, key=lambda x: -x["bytes"]):
    parts = r["path"].split("/")
    key = "/".join(parts[:3]) if len(parts) > 3 else r["path"]
    agg[key] += r["bytes"]
print("== not-bound, by group (top 25) ==")
for k, v in agg.most_common(25):
    print(f"{v:15,d} {v/2**30:8.3f} GiB  {k}")

print("== not-bound, files >= 10 MiB ==")
tot = 0
for r in sorted(free, key=lambda x: -x["bytes"]):
    if r["bytes"] >= 10*1024*1024:
        tot += r["bytes"]
        print(f"{r['bytes']:15,d}  {r['path']}")
print(f"subtotal >=10MiB not-bound: {tot:,d} B {tot/2**30:.3f} GiB")
(S0 / "cut-candidates.json").write_text(json.dumps(free, ensure_ascii=False, indent=1), encoding="utf-8")
