#!/usr/bin/env python3
"""T8: compare RTLSIM token lines (hidden + logits hex) against the frozen dual-target console records.
Frozen records: 8-本轮实验/Nano冻结问题双端验收-20261108/<NN>/gpu-console.log (SimX, already accepted CPU==GPU bit-identical).
"""
import json, os, sys
R = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
BASE = R + "/7-审计与验收/T8-20261120"
DUAL = R + "/8-本轮实验/Nano冻结问题双端验收-20261108"
def src(i):
    if i == 0: return BASE + "/A/runs/A-q0"
    if i == 3: return BASE + "/A/runs/A-q3"
    if i == 6: return BASE + "/C/runs/C-q6"
    return BASE + "/C/runs/C-q%02d" % i
def toks(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return [l.rstrip("\n") for l in f if l.startswith("STUDENT_NATIVE_TOKEN")]
res = []
for i in range(12):
    run = toks(src(i) + "/run.log")
    ref = toks(DUAL + "/%02d/gpu-console.log" % i)
    same = len(run) == len(ref) and all(a == b for a, b in zip(run, ref))
    hidden = sum(a.count(",") for a in run)
    res.append({"index": i, "run_lines": len(run), "ref_lines": len(ref), "identical": same})
    print("q%-2d lines=%-3d ref=%-3d identical=%s" % (i, len(run), len(ref), same))
json.dump(res, open(BASE + "/C/lines-diff.json", "w"), indent=1)
print("ALL_IDENTICAL", all(r["identical"] for r in res))
sys.exit(0 if all(r["identical"] for r in res) else 1)
