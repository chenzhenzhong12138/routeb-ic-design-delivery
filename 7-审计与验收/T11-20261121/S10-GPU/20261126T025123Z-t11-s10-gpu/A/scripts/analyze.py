#!/usr/bin/env python3
# A3/A4 取证：把 gpu/runs/<tag>/result.json 折算成 probe-breakdown.csv / probe-sum.csv /
# probe-perturb.txt / noise-repeat.txt / three-metrics.csv。
# 分母口径（profile §10）：share_of_expert_pct 分母 = 同一探针二进制的外框；
#   share_of_session_pct 分母 = 同一二进制整会话（PERF cycles）。两者不混用。
import json, os, csv

EXZ = "/mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu"
EVD = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A"
S9MAN = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261125T195013Z-t11-s9-gpu/tasks/S9G-B/candidate/manifest.json"

def load(tag):
    p = os.path.join(EXZ, "runs", tag, "result.json")
    return json.load(open(p)) if os.path.exists(p) else None

s9 = json.load(open(S9MAN))
tm = s9["candidate"]["three_metrics_ttft_decode_session"]
tags = ("q02_port1_r1", "q02_port1_r2", "q06_port1_r1", "q02_port_r1", "q06_port_r1", "q02_attr3", "q06_attr3")
runs = {t: load(t) for t in tags}
print("missing:", [k for k, v in runs.items() if v is None])

def sub_ph(r, ph):
    for s in r.get("sub", []):
        if s["phase"] == ph:
            return s
    return None

rows, sums = [], []
for q, tag in (("q02", "q02_attr3"), ("q06", "q06_attr3")):
    r = runs.get(tag)
    if not r or "sub" not in r:
        print("跳过", tag); continue
    sess = r["cycles"]
    tot = {k: 0 for k in ("rows", "s1", "s2", "s3", "s4", "outer_call", "outer_row")}
    for ph in ("prefill", "decode"):
        s = sub_ph(r, ph)
        if not s:
            continue
        for k in tot:
            tot[k] += s[k]
        sigma4 = s["s1"] + s["s2"] + s["s3"] + s["s4"]
        n = s["rows"] or 1
        rows.append({
            "q": q, "phase": ph, "rows": s["rows"], "calls": 2 * s["rows"],
            "S1_proj_norm_router": s["s1"], "S2_gateup_mac": s["s2"],
            "S3_silu_requant": s["s3"], "S4_down_mac_out": s["s4"],
            "Sigma4": sigma4, "outer_row": s["outer_row"], "outer_call": s["outer_call"],
            "unattributed_row": s["outer_row"] - sigma4, "S2S4": s["s2"] + s["s4"],
            "pct_S1_of_expert": round(100.0 * s["s1"] / s["outer_row"], 3) if s["outer_row"] else "",
            "pct_S2_of_expert": round(100.0 * s["s2"] / s["outer_row"], 3) if s["outer_row"] else "",
            "pct_S3_of_expert": round(100.0 * s["s3"] / s["outer_row"], 3) if s["outer_row"] else "",
            "pct_S4_of_expert": round(100.0 * s["s4"] / s["outer_row"], 3) if s["outer_row"] else "",
            "pct_Sigma4_of_expert": round(100.0 * sigma4 / s["outer_row"], 3) if s["outer_row"] else "",
            "pct_S2S4_of_expert": round(100.0 * (s["s2"] + s["s4"]) / s["outer_row"], 3) if s["outer_row"] else "",
            "pct_expert_of_session": round(100.0 * s["outer_row"] / sess, 3) if sess else "",
            "pct_S2S4_of_session": round(100.0 * (s["s2"] + s["s4"]) / sess, 3) if sess else "",
            "avg_row_S1": round(s["s1"] / n, 1), "avg_row_S2": round(s["s2"] / n, 1),
            "avg_row_S3": round(s["s3"] / n, 1), "avg_row_S4": round(s["s4"] / n, 1),
            "avg_row_expert": round(s["outer_row"] / n, 1),
            "avg_call_S2": round(s["s2"] / (2 * n), 1), "avg_call_S3": round(s["s3"] / (2 * n), 1),
            "avg_call_S4": round(s["s4"] / (2 * n), 1),
            "avg_call_outer_call": round(s["outer_call"] / (2 * n), 1),
            "session_cycles": sess,
        })
    sigma4 = tot["s1"] + tot["s2"] + tot["s3"] + tot["s4"]
    sums.append({
        "q": q, "rows_total": tot["rows"], "calls_total": 2 * tot["rows"],
        "S1": tot["s1"], "S2": tot["s2"], "S3": tot["s3"], "S4": tot["s4"],
        "Sigma4": sigma4, "outer_row_expert": tot["outer_row"], "outer_call": tot["outer_call"],
        "unattributed_expert_minus_Sigma4": tot["outer_row"] - sigma4,
        "coverage_pct_vs_expert": round(100.0 * sigma4 / tot["outer_row"], 3) if tot["outer_row"] else "",
        "coverage_pct_call_frame": round(100.0 * (tot["s2"] + tot["s3"] + tot["s4"]) / tot["outer_call"], 3) if tot["outer_call"] else "",
        "S2S4_pct_of_expert": round(100.0 * (tot["s2"] + tot["s4"]) / tot["outer_row"], 3) if tot["outer_row"] else "",
        "S3_pct_of_expert": round(100.0 * tot["s3"] / tot["outer_row"], 3) if tot["outer_row"] else "",
        "expert_pct_of_session": round(100.0 * tot["outer_row"] / sess, 3) if sess else "",
        "S2S4_pct_of_session": round(100.0 * (tot["s2"] + tot["s4"]) / sess, 3) if sess else "",
        "session_cycles": sess,
    })

od = os.path.join(EVD, "probe")
os.makedirs(od, exist_ok=True)
def wcsv(path, data):
    with open(path, "w", newline="", encoding="utf-8") as f:
        if not data:
            f.write(""); return
        w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
wcsv(os.path.join(od, "probe-breakdown.csv"), rows)
wcsv(os.path.join(od, "probe-sum.csv"), sums)

out = []
n1, n2 = runs.get("q02_port1_r1"), runs.get("q02_port1_r2")
Rq02 = None
if n1 and n2 and n1.get("cycles") and n2.get("cycles"):
    d = abs(n2["cycles"] - n1["cycles"]); Rq02 = 100.0 * d / n1["cycles"]
    out += ["q02 port1_q02 重复两次：r1=%d r2=%d |delta|=%d R=%.6f%%" % (n1["cycles"], n2["cycles"], d, Rq02),
            "r1 tokens=%s" % n1["tokens"], "r2 tokens=%s" % n2["tokens"],
            "token/hidden 输出逐字节一致=%s" % ("yes" if n1["tokens"] == n2["tokens"] else "no"),
            "r1 instrs=%s r2 instrs=%s" % (n1["instrs"], n2["instrs"])]
out.append("q06 本轮只跑一次（预算限制）；q06 的噪声 R 无独立样本，沿用 q02 同二进制重复值；S9 记录 R=0")
if Rq02 is not None:
    out.append("本轮噪声 R = %.6f%%（|Δcycles|/cycles，同一二进制、同题同环境）" % Rq02)
open(os.path.join(od, "noise-repeat.txt"), "w").write("\n".join(out) + "\n")

pout = ["# probe_perturb = (probe_session - uninstrumented_session)/uninstrumented_session",
        "# 无插桩参照 = port_q*（attr3 的直接父代码体，S9 二进制原样复制、本轮同环境重跑）", ""]
for q, pr, pb in (("q02", "q02_attr3", "q02_port_r1"), ("q06", "q06_attr3", "q06_port_r1")):
    a, b = runs.get(pr), runs.get(pb)
    if a and b and a.get("cycles") and b.get("cycles"):
        p = 100.0 * (a["cycles"] - b["cycles"]) / b["cycles"]
        pout.append("%s: probe(attr3)=%d  uninstrumented(port)=%d  delta=%d  perturb=%.6f%%  %s"
                    % (q, a["cycles"], b["cycles"], a["cycles"] - b["cycles"], p,
                       "SC3 触发(>1.0%)" if abs(p) > 1.0 else "OK(<=1.0%)"))
        pout.append("    tokens probe=%s" % a["tokens"])
        pout.append("    tokens uninstr=%s same=%s" % (b["tokens"], a["tokens"] == b["tokens"]))
for q, pr, pb in (("q02", "q02_attr3", "q02_port1_r1"), ("q06", "q06_attr3", "q06_port1_r1")):
    a, b = runs.get(pr), runs.get(pb)
    if a and b and a.get("cycles") and b.get("cycles"):
        pout.append("%s(参考,非 SC3 口径): probe vs port1_q*（本轮主指标件；代码体含 onecut 差异）=%.6f%%"
                    % (q, 100.0 * (a["cycles"] - b["cycles"]) / b["cycles"]))
open(os.path.join(od, "probe-perturb.txt"), "w").write("\n".join(pout) + "\n")

rows3 = []
def add(q, arm, inst, instrs, ttft, dec, sess, src):
    rows3.append({"q": q, "arm": arm, "instrumented": inst, "ttft_cycles": ttft,
                  "decode_cycles_per_step": dec, "session_cycles": sess, "instrs": instrs, "source": src})
for q, kp1, kp0, tagp in (("q02", "q02_port1", "q02_port", "q02_attr3"), ("q06", "q06_port1", "q06_port", "q06_attr3")):
    def norm3(x):
        if isinstance(x, dict): return x
        if isinstance(x, list) and len(x) >= 3: return {"ttft": x[0], "decode": x[1], "session": x[2]}
        return {}
    t = norm3(tm.get(kp1)); t0 = norm3(tm.get(kp0))
    add(q, "port1_q" + q[1:], "no", "", t.get("ttft"), t.get("decode"), t.get("session"), "S9 manifest 引用（不重算）")
    add(q, "port_q" + q[1:], "no", "", t0.get("ttft"), t0.get("decode"), t0.get("session"), "S9 manifest 引用（不重算）")
    r = runs.get(tagp)
    if r and r.get("cycles"):
        sc = r.get("step_cycles") or []
        ttft = sc[0] if sc else ""
        dec = round((r["gen_cycle"] - sc[0]) / (len(sc) - 1), 1) if (sc and len(sc) > 1 and r.get("gen_cycle")) else ""
        add(q, "attr3_q" + q[1:], "yes", r.get("instrs"), ttft, dec, r["cycles"], "本轮 run.log（PERF cycles / STEP_CYCLE / GEN_CYCLE）")
    r1 = runs.get("q02_port1_r1" if q == "q02" else "q06_port1_r1")
    if r1 and r1.get("cycles"):
        add(q, "port1_q" + q[1:], "no", r1.get("instrs"), "", "", r1["cycles"], "本轮 run.log PERF cycles（同一二进制本轮实测）")
    p0 = runs.get("q02_port_r1" if q == "q02" else "q06_port_r1")
    if p0 and p0.get("cycles"):
        add(q, "port_q" + q[1:], "no", p0.get("instrs"), "", "", p0["cycles"], "本轮 run.log PERF cycles（同一二进制本轮实测）")
wcsv(os.path.join(EVD, "three-metrics.csv"), rows3)
print(json.dumps(sums, ensure_ascii=False))
print(json.dumps(rows, ensure_ascii=False)[:1200])
