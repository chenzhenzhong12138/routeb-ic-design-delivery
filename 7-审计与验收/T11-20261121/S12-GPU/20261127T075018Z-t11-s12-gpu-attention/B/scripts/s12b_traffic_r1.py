#!/usr/bin/env python3
# S12G-B R1：确定性核对（与 r0 逐位）+ 真实访存统计解析 + B/traffic.csv + B/three-metrics.csv
import json, hashlib, os, re, sys
EVD = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B"
ARMS = ["ctrl_q02", "cand_q02", "ctrl_q02/rep2", "cand_q02/rep2",
        "ctrl_q06", "cand_q06", "ctrl_q06/rep2", "cand_q06/rep2"]
KEYS = ["total_num_read_requests", "total_num_write_requests", "total_num_other_requests", "memory_system_cycles"]
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
out = {"determinism": {}, "traffic": {}}
print("== R-B3 确定性核对（r1 vs r0，逐位）==")
ok = True
for a in ARMS:
    r0 = json.load(open(os.path.join(EVD, "runs", a, "result.json")))
    r1 = json.load(open(os.path.join(EVD, "runs-r1", a, "result.json")))
    same = (r0["cycles"] == r1["cycles"] and r0["instrs"] == r1["instrs"]
            and r0["tokenlines_sha256"] == r1["tokenlines_sha256"]
            and r0["tokens"] == r1["tokens"] and r1["exit"] == 0)
    ok = ok and same
    out["determinism"][a] = {"r0_cycles": r0["cycles"], "r1_cycles": r1["cycles"],
                             "r0_instrs": r0["instrs"], "r1_instrs": r1["instrs"],
                             "tokenlines_sha_equal": r0["tokenlines_sha256"] == r1["tokenlines_sha256"],
                             "identical": same}
    print("  %-14s cycles %s/%s instrs %s/%s toks_sha_equal=%s => %s" % (
        a, r0["cycles"], r1["cycles"], r0["instrs"], r1["instrs"],
        r0["tokenlines_sha256"] == r1["tokenlines_sha256"], "SAME" if same else "DIFF"))
out["all_identical"] = ok

print("== R-B4 真实访存统计 ==")
rows = []
for a in ARMS:
    q = "q02" if "q02" in a else "q06"
    arm = "ctrl" if a.startswith("ctrl") else "cand"
    rep = "rep2" if a.endswith("rep2") else "rep1"
    p = os.path.join(EVD, "runs-r1", a, "ramulator.stats.log")
    if not os.path.exists(p) or os.path.getsize(p) < 200:
        print("  %-14s MISSING/short: exists=%s bytes=%s" % (a, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else -1))
        rows.append({"question": q, "arm": arm, "rep": rep, "read": None, "write": None,
                     "other": None, "mem_cycles": None, "src_sha256": "MISSING"})
        continue
    txt = open(p, encoding="utf-8", errors="replace").read()
    v = {}
    for k in KEYS:
        m = re.search(r"(?m)^\s*%s:\s*(\d+)\s*$" % k, txt)
        v[k] = int(m.group(1)) if m else None
    rows.append({"question": q, "arm": arm, "rep": rep,
                 "read": v[KEYS[0]], "write": v[KEYS[1]], "other": v[KEYS[2]],
                 "mem_cycles": v[KEYS[3]], "src_sha256": sha(p)})
    print("  %-14s read=%s write=%s other=%s mem_cycles=%s bytes=%d" % (
        a, v[KEYS[0]], v[KEYS[1]], v[KEYS[2]], v[KEYS[3]], os.path.getsize(p)))

with open(os.path.join(EVD, "traffic.csv"), "w") as f:
    f.write("question,arm,rep,read_requests,write_requests,other_requests,memory_system_cycles,src_sha256\n")
    for r in rows:
        f.write("%s,%s,%s,%s,%s,%s,%s,%s\n" % (r["question"], r["arm"], r["rep"],
                r["read"], r["write"], r["other"], r["mem_cycles"], r["src_sha256"]))

print("== control -> cand 变化（正=变大=回退）==")
cmp = {}
for q in ("q02", "q06"):
    sub = [r for r in rows if r["question"] == q]
    c = [r for r in sub if r["arm"] == "ctrl" and r["read"] is not None]
    d = [r for r in sub if r["arm"] == "cand" and r["read"] is not None]
    if not c or not d:
        print("  %s 缺行，跳过" % q); cmp[q] = {"missing": True}; continue
    e = {}
    for k in ("read", "write", "other", "mem_cycles"):
        cmin, dmin = min(r[k] for r in c), min(r[k] for r in d)
        e[k] = {"ctrl": sorted(set(r[k] for r in c)), "cand": sorted(set(r[k] for r in d)),
                "delta": dmin - cmin, "pct": round(100.0 * (dmin - cmin) / cmin, 4) if cmin else None}
        print("  %s %-10s ctrl=%s cand=%s delta=%+d pct=%+0.4f%%" % (
            q, k, sorted(set(r[k] for r in c)), sorted(set(r[k] for r in d)), dmin - cmin,
            (100.0 * (dmin - cmin) / cmin) if cmin else 0.0))
    e["any_regression_gt_5pct"] = any((v["pct"] is not None and v["pct"] > 5.0) for v in e.values() if isinstance(v, dict))
    cmp[q] = e
out["traffic_compare"] = cmp

# three-metrics.csv：驶 0 的 8 行数值原样保留（含 host_seconds），traffic 列取 r1 实测；tokens 用 '|'（R-B6）
hdr = ("task,question,arm,run,cycles_uninstrumented,instrs,ipc,ttft,decode,host_seconds,exit,tokens,"
       "read_requests,write_requests,other_requests,memory_system_cycles")
lines = [hdr]
for a in ARMS:
    q = "q02" if "q02" in a else "q06"
    arm = "ctrl" if a.startswith("ctrl") else "cand"
    rep = "rep2" if a.endswith("rep2") else "rep1"
    r0 = json.load(open(os.path.join(EVD, "runs", a, "result.json")))
    t = next((x for x in rows if x["question"] == q and x["arm"] == arm and x["rep"] == rep), {})
    lines.append("S12-GPU,%s,%s,%s,%s,%s,%s,NA,NA,%s,%s,%s,%s,%s,%s,%s" % (
        q, arm, rep, r0["cycles"], r0["instrs"], r0["ipc"], r0["host_seconds"], r0["exit"],
        "|".join(str(x) for x in r0["tokens"]), t.get("read"), t.get("write"), t.get("other"), t.get("mem_cycles")))
open(os.path.join(EVD, "three-metrics.csv"), "w").write("\n".join(lines) + "\n")
json.dump(out, open(os.path.join(EVD, "raw", "r1-check.json"), "w"), indent=1, ensure_ascii=False)
print("== 汇总 ==")
print("all_identical=%s" % ok)
print("traffic_rows=%d" % len(rows))
print("traffic.csv / three-metrics.csv 已写；r1-check.json 已写")
