#!/usr/bin/env python3
# S11G-B 汇总：逐位比对 + 周期/指令/流量/宿主时间对照
import json, os, re, hashlib, sys

EVD = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne/B"
BS9 = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S9-GPU/20261125T195013Z-t11-s9-gpu/B/runs"
BASE = {"q02": ("port1_q02", 5007746, 509495), "q06": ("port1_q06", 17451278, 1763240)}
RUNS = [("ctrl_q02","q02","ctrl_q02",""), ("cand_q02","q02","cand_q02",""),
        ("ctrl_q02_rep2","q02","ctrl_q02","rep2"), ("cand_q02_rep2","q02","cand_q02","rep2"),
        ("ctrl_q06","q06","ctrl_q06",""), ("cand_q06","q06","cand_q06",""),
        ("ctrl_q06_rep2","q06","ctrl_q06","rep2"), ("cand_q06_rep2","q06","cand_q06","rep2")]

def rj(p):
    with open(p, encoding="utf-8") as f: return json.load(f)

def traffic(p):
    out = {}
    if not os.path.exists(p): return out
    for line in open(p, encoding="utf-8", errors="replace"):
        m = re.match(r"\s+(total_num_\w+|memory_system_cycles):\s+(\d+)", line)
        if m: out[m.group(1)] = int(m.group(2))
    return out

L = []
def say(s=""):
    L.append(s)

say("=== S11G-B 汇总 (%s) ===" % "2026-11-26")
res = {}
for tag, q, stem, sub in RUNS:
    d = os.path.join(EVD, "runs", stem, sub) if sub else os.path.join(EVD, "runs", stem)
    r = rj(os.path.join(d, "result.json"))
    bl = os.path.join(BS9, BASE[q][0], "tokenlines.txt")
    mine = os.path.join(d, "tokenlines.txt")
    a = open(bl, "rb").read(); b = open(mine, "rb").read()
    m = {"dir": d, "cycles": r.get("cycles"), "instrs": r.get("instrs"), "ipc": r.get("ipc"),
         "host": r.get("host_seconds"), "exit": r.get("exit"), "tokens": r.get("tokens"),
         "steps": r.get("steps"), "status_line": r.get("status_line"),
         "tokenlines_sha": hashlib.sha256(b).hexdigest(),
         "tokenlines_equal_baseline": (a == b),
         "tokenlines_bytes": len(b),
         "traffic": traffic(os.path.join(d, "ramulator.stats.log")),
         "log_lines": {},
         }
    # 现场 grep 复核：TTFT / decode / SECTION 是否存在于本输出
    txt = open(os.path.join(d, "run.log"), encoding="utf-8", errors="replace").read()
    for k in ["STUDENT_NATIVE_SECTION", "TTFT", "DECODE", "STUDENT_NATIVE_STEP_CYCLE"]:
        m["log_lines"][k] = len(re.findall(k, txt))
    res[tag] = m

say("")
say("--- 逐位一致性（token/hidden/logits/步数，与 S9 冻结基线）---")
for tag, _, _, _ in RUNS:
    m = res[tag]
    say("%-14s equal=%-5s bytes=%-6d sha=%s tokens=%s status=%s exit=%s"
        % (tag, m["tokenlines_equal_baseline"], m["tokenlines_bytes"], m["tokenlines_sha"][:12], m["tokens"], m["status_line"], m["exit"]))

say("")
say("--- 周期 / 指令 / 宿主时间 ---")
for tag, _, _, _ in RUNS:
    m = res[tag]
    say("%-14s cycles=%-10s instrs=%-9s ipc=%-8s host=%-7s" % (tag, m["cycles"], m["instrs"], m["ipc"], m["host"]))

say("")
say("--- 控制臂 vs S9 冻结基线（B-G1：token 逐位 + |Δcycles| ≤ 0.1%）---")
for tag, q, _, _ in RUNS:
    if not tag.startswith("ctrl"): continue
    m = res[tag]; bc, bi = BASE[q][1], BASE[q][2]
    dc = (m["cycles"] - bc) / bc * 100.0
    di = (m["instrs"] - bi) / bi * 100.0
    say("%-14s Δcycles=%+d (%+.6f%%) Δinstrs=%+d (%+.6f%%) 判据|Δ|≤0.1%% -> %s"
        % (tag, m["cycles"]-bc, dc, m["instrs"]-bi, di, "PASS" if abs(dc) <= 0.1 else "FAIL"))
    m["d_cycles_vs_base_pct"] = dc

say("")
say("--- 候选臂 vs 控制臂（同题同轮配对）---")
pairs = [("q02","ctrl_q02","cand_q02"), ("q02","ctrl_q02_rep2","cand_q02_rep2"),
         ("q06","ctrl_q06","cand_q06"), ("q06","ctrl_q06_rep2","cand_q06_rep2")]
rows = []
for q, ct, cd in pairs:
    c, d = res[ct], res[cd]
    dc = d["cycles"] - c["cycles"]; pc = dc / c["cycles"] * 100.0
    di = d["instrs"] - c["instrs"]; pi = di / c["instrs"] * 100.0
    dh = d["host"] - c["host"]; ph = dh / c["host"] * 100.0
    say("%s %-14s vs %-10s Δcycles=%+d (%+.4f%%) Δinstrs=%+d (%+.4f%%) Δhost=%+.2fs (%+.2f%%)"
        % (q, cd, ct, dc, pc, di, pi, dh, ph))
    rows.append((q, ct, cd, c["cycles"], d["cycles"], dc, pc, c["instrs"], d["instrs"], di, pi, c["host"], d["host"], ph))

say("")
say("--- 同题重复极差（2 次）---")
for q, a_, b_ in [("q02","ctrl_q02","ctrl_q02_rep2"), ("q02","cand_q02","cand_q02_rep2"),
                  ("q06","ctrl_q06","ctrl_q06_rep2"), ("q06","cand_q06","cand_q06_rep2")]:
    x, y = res[a_], res[b_]
    say("%-22s cycles %d / %d 极差=%d  2x极差=%d  instrs %d / %d 极差=%d  完全一致=%s"
        % (q + "/" + a_.split("_")[0], x["cycles"], y["cycles"], abs(x["cycles"]-y["cycles"]), 2*abs(x["cycles"]-y["cycles"]),
           x["instrs"], y["instrs"], abs(x["instrs"]-y["instrs"]),
           (x["cycles"] == y["cycles"] and x["instrs"] == y["instrs"])))

say("")
say("--- ramulator 流量对照 ---")
for tag, _, _, _ in RUNS:
    t = res[tag]["traffic"]
    say("%-14s read=%-7s write=%-6s other=%-2s mem_cycles=%s"
        % (tag, t.get("total_num_read_requests"), t.get("total_num_write_requests"),
           t.get("total_num_other_requests"), t.get("memory_system_cycles")))

say("")
say("--- 收益 vs 波动（B-G3：|Δ| > 2 x 控制重复极差）---")
for q, ct, cd in [("q02","ctrl_q02","cand_q02"), ("q06","ctrl_q06","cand_q06")]:
    c1 = res[ct]["cycles"]; c2 = res[ct + "_rep2"]["cycles"]
    rng = abs(c1 - c2)
    for which, tag in [("r1", cd), ("r2", cd + "_rep2")]:
        d = res[tag]["cycles"]
        say("%s %s Δ=%+d  控制极差=%d  2x极差=%d  -> %s" % (q, which, d - c1, rng, 2*rng,
            "成立" if abs(d - c1) > 2*rng else ("成立(2x极差=0)" if rng == 0 and d != c1 else "不成立")))

say("")
say("--- 三指标字段可得性（本 PERF 输出）---")
for tag, _, _, _ in RUNS[:2] + RUNS[4:6]:
    say("%-14s SECTION=%d TTFT=%d DECODE=%d STEP_CYCLE=%d"
        % (tag, res[tag]["log_lines"]["STUDENT_NATIVE_SECTION"], res[tag]["log_lines"]["TTFT"],
           res[tag]["log_lines"]["DECODE"], res[tag]["log_lines"]["STUDENT_NATIVE_STEP_CYCLE"]))

say("")
say("--- three-metrics.csv 行（session=无插桩设备周期）---")
say("task,question,arm,run,cycles_uninstrumented,instrs,ipc,ttft,decode,host_seconds,exit")
for tag, q, _, _ in RUNS:
    m = res[tag]
    say("S11G-B,%s,%s,%s,%d,%d,%s,NA(本输出无此字段),NA(本输出无此字段),%s,%s"
        % (q, "ctrl" if tag.startswith("ctrl") else "cand", tag, m["cycles"], m["instrs"], m["ipc"], m["host"], m["exit"]))

out = "\n".join(L)
open(os.path.join(EVD, "analysis.txt"), "w", encoding="utf-8").write(out + "\n")
json.dump(res, open(EVD + "/summary.json", "w"), indent=1)
print(out)
