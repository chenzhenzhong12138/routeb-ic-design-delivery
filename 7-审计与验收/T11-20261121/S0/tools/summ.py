import json
from pathlib import Path
rows = json.loads(Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\S0\variant-matrix.json").read_text(encoding="utf-8"))
print("variants", len(rows))
v = [r["vsim_sha256"] for r in rows if "vsim_sha256" in r]
print("with Vsim", len(v), "unique", set(v))
print("no Vsim:", [r["dir"] for r in rows if "vsim_sha256" not in r])
print("c_changed:", sorted({r["c_changed"] for r in rows}))
print("simv_changed:", sorted({r["simv_changed_lines"] for r in rows if "simv_changed_lines" in r}))
print("c shas:", sorted({r["c_sha256"][:8] for r in rows}))
