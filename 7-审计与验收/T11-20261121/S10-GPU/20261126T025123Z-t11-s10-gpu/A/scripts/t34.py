#!/usr/bin/env python3
# T3 三指标重标（profile §9 变更 3）+ T4 tokenlines 补内容（不重跑）
import json, os, re, hashlib, csv
G = "/mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu"
EVD = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A"
S9MAN = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261125T195013Z-t11-s9-gpu/tasks/S9G-B/candidate/manifest.json"

def rj(tag):
    p = os.path.join(G, "runs", tag, "result.json")
    return json.load(open(p)) if os.path.exists(p) else None

# ---------- T4：tokenlines 从 run.log 重新提取（不改 run.log/result.json） ----------
print("== T4 tokenlines ==")
for tag in sorted(os.listdir(os.path.join(G, "runs"))):
    out = os.path.join(G, "runs", tag)
    lg = os.path.join(out, "run.log")
    if not os.path.exists(lg): continue
    lines = [l for l in open(lg, encoding="utf-8", errors="replace").read().splitlines() if l.startswith("STUDENT_NATIVE_TOKEN")]
    with open(os.path.join(out, "tokenlines.txt"), "w", encoding="utf-8") as f:
        f.write("".join(l + "\n" for l in lines))
    r = rj(tag) or {}
    steps = r.get("steps")
    ok = (len(lines) == steps) and len(lines) > 0
    print("  %-17s lines=%2d steps=%s bytes=%d %s" % (tag, len(lines), steps,
          os.path.getsize(os.path.join(out, "tokenlines.txt")), "OK" if ok else "MISMATCH"))

# ---------- T3：三指标 ----------
s9 = json.load(open(S9MAN))["candidate"]["three_metrics_ttft_decode_session"]
S9KEYNOTE = "S9 manifest three_metrics_ttft_decode_session[%s]（S9 侧该值为插桩件 attr2*/attr2p* 的最后一步 STEP_CYCLE）"
rows = []
def add(q, arm, inst, srcfile, ttft, dec, sess, steps, note):
    rows.append({"q": q, "arm": arm, "instrumented": inst, "source_file": srcfile,
                 "ttft": ttft, "decode": dec, "session": sess, "steps": steps, "note": note})

UNI = [("q02", "port1_q02", "q02_port1_r1", 4), ("q02", "port1_q02", "q02_port1_r2", 4),
       ("q02", "port1_q02_libs", "port1_q02_libs", 4), ("q02", "port_q02", "q02_port_r1", 4),
       ("q06", "port1_q06", "q06_port1_r1", 11), ("q06", "port_q06", "q06_port_r1", 11)]
for q, arm, tag, steps in UNI:
    r = rj(tag)
    if not r: 
        print("  缺", tag); continue
    add(q, arm, "no", "gpu/runs/%s/run.log PERF 行" % tag, "NA", "NA", r["cycles"], r["steps"],
        "无插桩件：TTFT/decode 不产于该件（无 STEP_CYCLE 行）→ NA；session=该件自己的 PERF cycles")
for q, arm, tag, steps in (("q02", "attr3_q02", "q02_attr3", 4), ("q06", "attr3_q06", "q06_attr3", 11)):
    r = rj(tag)
    sc = r.get("step_cycles") or []
    ttft = sc[0] if sc else "NA"
    dec = round((sc[-1] - sc[0]) / (len(sc) - 1), 1) if len(sc) > 1 else "NA"
    add(q, arm, "yes", "gpu/runs/%s/run.log STEP_CYCLE 行（%d 步）" % (tag, len(sc)), ttft, dec, sc[-1] if sc else "NA",
        r["steps"], "插桩件：session=最后一步 STEP_CYCLE(%s)；整会话 PERF cycles=%d 另用于 perturb" % (sc[-1] if sc else "NA", r["cycles"]))
for q, key in (("q02", "q02_port1"), ("q02", "q02_port"), ("q06", "q06_port1"), ("q06", "q06_port")):
    v = s9.get(key) or []
    add(q, "S9-" + key, "yes", S9KEYNOTE % key, v[0] if len(v) > 0 else "NA",
        v[1] if len(v) > 1 else "NA", v[2] if len(v) > 2 else "NA", 4 if q == "q02" else 11,
        "对照组：S9 引用值，插桩件口径；不参与本轮 perturb，不与本轮无插桩件的 PERF cycles 拼接")
with open(os.path.join(EVD, "three-metrics.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["q", "arm", "instrumented", "source_file", "ttft", "decode", "session", "steps", "note"])
    w.writeheader(); w.writerows(rows)
print("== T3 three-metrics.csv rows=%d ==" % len(rows))
for r in rows: print("  ", r["q"], r["arm"], r["instrumented"], r["ttft"], r["decode"], r["session"])

# ---------- perturb 重算（同口径 PERF cycles） ----------
out = ["# probe_perturb = (probe_session - uninstrumented_session)/uninstrumented_session",
       "# 两件都用**该二进制自己的整会话 PERF cycles**（同口径；表格 session 列按 profile §9 变更 3 另填最后一步 STEP_CYCLE，两者不得混用）", ""]
for q, tagp, tagu in (("q02", "q02_attr3", "q02_port_r1"), ("q06", "q06_attr3", "q06_port_r1")):
    a, b = rj(tagp), rj(tagu)
    p = 100.0 * (a["cycles"] - b["cycles"]) / b["cycles"]
    out += ["%s: probe(attr3)=%d  uninstrumented(port)=%d  delta=%d  perturb=%.6f%%  %s" % (
              q, a["cycles"], b["cycles"], a["cycles"] - b["cycles"], p, "SC3 触发(>1.0%)" if abs(p) > 1.0 else "OK"),
            "    tokens probe=%s" % a["tokens"],
            "    tokens uninstr=%s same=%s" % (b["tokens"], a["tokens"] == b["tokens"]),
            "    与 tester 复算值比对：4.699074 / 4.341194（本文件同公式同代入）"]
open(os.path.join(EVD, "probe", "probe-perturb.txt"), "w").write("\n".join(out) + "\n")
print("== perturb 重算 ==")
print("\n".join(out[-6:]))
