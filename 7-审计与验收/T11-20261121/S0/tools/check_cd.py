# -*- coding: utf-8 -*-
import csv, json, hashlib
from pathlib import Path
ROOT = Path(r"D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付")
S0 = ROOT / "7-审计与验收/T11-20261121/S0"
trace = json.loads(Path(r"C:\Users\czz\AppData\Local\Temp\t11s0\audit-access-trace.json").read_text(encoding="utf-8"))
bound = {str(Path(p).resolve()).lower() for p in trace["opened"]}
def free(rel):
    return str((ROOT / rel).resolve()).lower() not in bound
cand = []
for p in (ROOT / "8-本轮实验").rglob("bios.elf.map"):
    cand.append((p.relative_to(ROOT).as_posix(), "BUILD_MAP", "BIOS 链接映射，构建副产物，可由 bios.elf 重建"))
for rel in [
 "8-本轮实验/全100案例双后端-20261104T134332Z/gpu-simx/official-results.json",
 "8-本轮实验/全100案例双后端-20261104T134532Z/cpu-rtl/official-results.json",
 "8-本轮实验/20261029T053512179194Z-cpu-baseline/official-numeric-report.json",
 "8-本轮实验/20261029T055241769167Z-cpu-topk/official-numeric-report.json",
 "8-本轮实验/GPU-RNE与组合候选/combined/official-results.json",
 "8-本轮实验/GPU-RNE与组合候选/rne/official-results.json",
 "8-本轮实验/gpu-topk全100案例-20261104T140209Z/gpu-simx/official-results.json",
]:
    cand.append((rel, "SUPERSEDED_RAW", "历史探索期原始记录（2026-10-29/11-04），已被 4-六baseline证据 与 2026-11-08 独立封存板取代"))
tot = 0
for rel, cat, why in cand:
    p = ROOT / rel
    print(("free  " if free(rel) else "BOUND ") + f"{p.stat().st_size:12,d}  {rel}")
    tot += p.stat().st_size
print("candidate bytes", tot)
