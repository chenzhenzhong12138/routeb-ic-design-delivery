#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1-T-D 父版 12 题逐题台账采集器（只采集、不下结论、不重跑任何仿真）。

只读：
  8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/00..11/{case-status.json,console.log}
  8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/status.json
  8-本轮实验/nano-fixedrom-{baseline,stride,final-rne15,final-stride_rne15}-*/status.json（4 个封存变体，公式复算用）
只写：
  S1/T-D/parent-12.csv, S1/T-D/questions/*.txt, S1/T-D/console-lines/*.txt, S1/T-D/raw/*.json

口径（写死）：
  per_token_decode = mean(decode_intervals_cycles)；per_token_decode_x100 = round(mean*100)（整数存储）
  sigma_op_cycles   = op1 + op2 + op3（Σop，与 T-A/COUNTER-AUDIT.md §4.3 同口径）
  question_sha256   = sha256(questions/<case_id>.txt 的字节，UTF-8，无 BOM、无追加换行)
"""
import csv, hashlib, json, re, sys
from pathlib import Path
from statistics import mean

P = Path(__file__).resolve()
WORKROOT = P.parents[5]
TD = P.parents[1]
FROZEN = WORKROOT / "8-本轮实验" / "CPU-Nano固定ROM-组合冻结12题-1794286018612642703"
EXP = WORKROOT / "8-本轮实验"

SEALED = [
    ("baseline",      "nano-fixedrom-baseline-1794284177187099883"),
    ("stride",        "nano-fixedrom-stride-1794284999705911797"),
    ("rne15",         "nano-fixedrom-final-rne15-1794285416597010558"),
    ("stride_rne15",  "nano-fixedrom-final-stride_rne15-1794285560216420872"),
]

COLS = ["case_id","question","question_sha256","variant","candidate_sha256","tokens","n_tokens",
        "ttft_cycles","per_token_decode_x100","session_cycles","decode_intervals",
        "op1_cycles","op2_cycles","op3_cycles","sigma_op_cycles",
        "instructions","ibus_bytes","dbus_bytes","dma_bytes",
        "console_sha256_ok","formula_recheck_ok","notes"]

RE_TOKEN = re.compile(r"^STUDENT_NATIVE_TOKEN step=(\d+) token=(\d+) elapsed_cycles=(\d+):(\d+)")
RE_OP    = re.compile(r"^STUDENT_NATIVE_OPERATOR op=(\d+) cycles=(\d+):(\d+)")
RE_CPU   = re.compile(r"^STUDENT_NATIVE_CPU status=(\d+) count=(\d+) cycles=(\d+):(\d+) "
                      r"instructions=(\d+):(\d+) ibus_bytes=(\d+):(\d+) dbus_bytes=(\d+):(\d+) dma_bytes=(\d+):(\d+)")
RE_DONE  = re.compile(r"^STUDENT_NATIVE_CPU_COMPLETE count=(\d+) p1=(\d+) p2=(\d+) p3=(\d+)")
RE_BEGIN = re.compile(r"^STUDENT_NATIVE_CPU_BEGIN prompt_tokens=(\d+) max_tokens=(\d+)")

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def hilo(hi, lo):
    return (int(hi) << 32) | int(lo)

def parse_console(text):
    toks, ops, cpu, done, begin = [], {}, None, None, None
    native_lines = []
    for raw in text.splitlines():
        line = raw.rstrip("\r")
        if "STUDENT_NATIVE_" in line:
            native_lines.append(line)
        s = line.strip()
        m = RE_TOKEN.match(s)
        if m:
            toks.append({"step": int(m.group(1)), "token": int(m.group(2)),
                         "elapsed_cycles": hilo(m.group(3), m.group(4))})
            continue
        m = RE_OP.match(s)
        if m:
            ops[int(m.group(1))] = hilo(m.group(2), m.group(3))
            continue
        m = RE_CPU.match(s)
        if m:
            cpu = {"status": int(m.group(1)), "count": int(m.group(2)),
                   "cycles": hilo(m.group(3), m.group(4)),
                   "instructions": hilo(m.group(5), m.group(6)),
                   "ibus_bytes": hilo(m.group(7), m.group(8)),
                   "dbus_bytes": hilo(m.group(9), m.group(10)),
                   "dma_bytes": hilo(m.group(11), m.group(12))}
            continue
        m = RE_DONE.match(s)
        if m:
            done = {"count": int(m.group(1)), "p1": int(m.group(2)),
                    "p2": int(m.group(3)), "p3": int(m.group(4))}
            continue
        m = RE_BEGIN.match(s)
        if m:
            begin = {"prompt_tokens": int(m.group(1)), "max_tokens": int(m.group(2))}
    return {"tokens": toks, "ops": ops, "cpu": cpu, "complete": done,
            "begin": begin, "native_lines": native_lines}

def formula_check(di, ptd):
    """返回 (ok, recomputed_mean, err)"""
    if not di or ptd is None:
        return (False, None, None)
    m = mean(di)
    return (abs(m - ptd) <= 0.005, m, abs(m - ptd))

def main():
    for sub in ("questions", "console-lines", "raw"):
        (TD / sub).mkdir(parents=True, exist_ok=True)

    top = json.loads((FROZEN / "status.json").read_text(encoding="utf-8"))
    top_records = {r["index"]: r for r in top.get("records", [])}

    # ---- 校验 1：指标公式复算（4 个封存变体，先做；全过才允许填该列）----
    sealed_rows = []
    for label, d in SEALED:
        st = json.loads((EXP / d / "status.json").read_text(encoding="utf-8"))
        r0 = (st.get("runs") or [{}])[0]
        di = r0.get("decode_intervals_cycles") or []
        ptd = r0.get("per_token_decode_cycles")
        ok, m, err = formula_check(di, ptd)
        # console 侧佐证（若归档里有 console）
        cons = sorted((EXP / d).glob("console*.log"))
        cchk = {"console_file": None, "ttft_eq_step0": None, "session_eq_last_elapsed": None,
                "tail_cycles": None, "ops_match": None}
        if cons:
            cp = cons[0]
            pc = parse_console(cp.read_bytes().decode("utf-8", "replace"))
            cchk["console_file"] = str(cp.relative_to(WORKROOT))
            if pc["tokens"]:
                cchk["ttft_eq_step0"] = (pc["tokens"][0]["elapsed_cycles"] == r0.get("ttft_cycles"))
                last = pc["tokens"][-1]["elapsed_cycles"]
                cchk["session_eq_last_elapsed"] = (last == r0.get("session_cycles"))
                cchk["tail_cycles"] = r0.get("session_cycles") - last
            oc = r0.get("operator_cycles") or {}
            if pc["ops"]:
                cchk["ops_match"] = all(pc["ops"].get(int(k)) == v for k, v in oc.items())
        sealed_rows.append({
            "variant": label, "archive": d,
            "variant_field": st.get("variant"), "candidate_sha256": st.get("candidate_sha256"),
            "tokens": r0.get("tokens"), "decode_intervals_cycles": di,
            "per_token_decode_cycles_reported": ptd, "per_token_decode_cycles_recomputed": m,
            "abs_error": err, "ok": ok,
            "ttft_cycles": r0.get("ttft_cycles"), "session_cycles": r0.get("session_cycles"),
            "operator_cycles": r0.get("operator_cycles"),
            "console_side_checks": cchk,
        })
    sealed_all_ok = all(x["ok"] for x in sealed_rows)

    # ---- 12 题 ----
    rows, raw_cases, console_checks = [], [], []
    for i in range(12):
        cid = "%02d" % i
        d = FROZEN / cid
        cs = json.loads((d / "case-status.json").read_text(encoding="utf-8"))
        r0 = cs["runs"][0]
        q = cs["question"]
        qbytes = q.encode("utf-8")
        (TD / "questions" / (cid + ".txt")).write_bytes(qbytes)
        qsha = sha_bytes(qbytes)

        con_bytes = (d / "console.log").read_bytes()
        con_text = con_bytes.decode("utf-8", "replace")
        pc = parse_console(con_text)
        (TD / "console-lines" / (cid + ".txt")).write_text(
            "\n".join(pc["native_lines"]) + "\n", encoding="utf-8")

        con_sha = sha_bytes(con_bytes)
        con_sha_ok = (con_sha == r0.get("console_sha256"))

        toks_report = r0.get("tokens") or []
        toks_console = [t["token"] for t in pc["tokens"]]
        tokens_match = (toks_report == toks_console)
        ops_report = r0.get("operator_cycles") or {}
        ops_match = bool(pc["ops"]) and all(pc["ops"].get(int(k)) == v for k, v in ops_report.items())
        tlc = r0.get("target_logical_counters") or {}
        cpu = pc["cpu"] or {}
        counters_match = bool(cpu) and all(cpu.get(k) == tlc.get(k) for k in
                                           ("instructions", "ibus_bytes", "dbus_bytes", "dma_bytes"))
        cycles_match = bool(cpu) and cpu.get("cycles") == r0.get("session_cycles")
        ttft_eq_step0 = bool(pc["tokens"]) and pc["tokens"][0]["elapsed_cycles"] == r0.get("ttft_cycles")
        last_elapsed = pc["tokens"][-1]["elapsed_cycles"] if pc["tokens"] else None
        tail = (r0.get("session_cycles") - last_elapsed) if last_elapsed is not None else None

        di = r0.get("decode_intervals_cycles") or []
        ptd = r0.get("per_token_decode_cycles")
        f_ok, f_mean, f_err = formula_check(di, ptd)
        ptd_x100 = int(round(f_mean * 100)) if f_mean is not None else None
        di_ok = (len(di) == max(len(toks_report) - 1, 0))
        self_ok = (ptd_x100 == int(round(mean(di) * 100))) if di else False
        formula_ok = bool(f_ok and di_ok and self_ok and sealed_all_ok)

        tr = top_records.get(i, {})
        top_tokens_match = (tr.get("tokens") == toks_report)
        top_counts_match = (tr.get("target_counts") == tlc)
        top_console_match = (tr.get("console_sha256") == con_sha)

        notes = "; ".join([
            "repeat_requested=%s" % cs.get("repeat_requested"),
            "cpu_begin=prompt_tokens:%s,max_tokens:%s" % ((pc["begin"] or {}).get("prompt_tokens"), (pc["begin"] or {}).get("max_tokens")),
            "cpu_complete=present(count=%s,p1=%s,p2=%s,p3=%s)" % ((pc["complete"] or {}).get("count"), (pc["complete"] or {}).get("p1"), (pc["complete"] or {}).get("p2"), (pc["complete"] or {}).get("p3")),
            "token_lines=%d" % len(pc["tokens"]),
            "operator_lines=%d" % len(pc["ops"]),
            "tokens_match_run=%d" % int(tokens_match),
            "ops_match_run=%d" % int(ops_match),
            "counters_match_console=%d" % int(counters_match),
            "cpu_cycles_eq_session=%d" % int(cycles_match),
            "ttft_eq_step0=%d" % int(ttft_eq_step0),
            "tail_after_last_step=%s" % tail,
            "di_len_ok=%d" % int(di_ok),
            "token_match_field=%s" % cs.get("runs", [{}])[0].get("token_match"),
            "top_status_tokens_match=%d" % int(top_tokens_match),
            "top_status_counts_match=%d" % int(top_counts_match),
            "top_status_console_match=%d" % int(top_console_match),
            "trace_sha=%s" % str(r0.get("token_hidden_logits_trace_sha256"))[:16],
            "pair_bit_identical=%s" % r0.get("paired_token_hidden_logits_bit_identical"),
            "frozen_image_sha256=%s" % str(tr.get("frozen_image_sha256"))[:16],
        ])

        rows.append({
            "case_id": cid, "question": q, "question_sha256": qsha,
            "variant": cs.get("variant"), "candidate_sha256": cs.get("candidate_sha256"),
            "tokens": "|".join(str(t) for t in toks_report), "n_tokens": len(toks_report),
            "ttft_cycles": r0.get("ttft_cycles"), "per_token_decode_x100": ptd_x100,
            "session_cycles": r0.get("session_cycles"),
            "decode_intervals": "|".join(str(x) for x in di),
            "op1_cycles": ops_report.get("1"), "op2_cycles": ops_report.get("2"),
            "op3_cycles": ops_report.get("3"),
            "sigma_op_cycles": (ops_report.get("1", 0) + ops_report.get("2", 0) + ops_report.get("3", 0)),
            "instructions": tlc.get("instructions"), "ibus_bytes": tlc.get("ibus_bytes"),
            "dbus_bytes": tlc.get("dbus_bytes"), "dma_bytes": tlc.get("dma_bytes"),
            "console_sha256_ok": str(con_sha_ok).lower(),
            "formula_recheck_ok": str(formula_ok).lower(),
            "notes": notes,
        })
        raw_cases.append({
            "case_id": cid, "dir": str(d.relative_to(WORKROOT)),
            "question": q, "question_sha256": qsha, "variant": cs.get("variant"),
            "requested_variant": cs.get("requested_variant"),
            "candidate_sha256": cs.get("candidate_sha256"),
            "checkpoint_sha256": cs.get("checkpoint_sha256"),
            "simulator_sha256": cs.get("simulator_sha256"),
            "runs0": r0, "console_parse": {k: v for k, v in pc.items() if k != "native_lines"},
            "checks": {
                "console_sha256_file": con_sha,
                "console_sha256_reported": r0.get("console_sha256"),
                "console_sha256_ok": con_sha_ok,
                "tokens_match_console": tokens_match,
                "ops_match_console": ops_match,
                "counters_match_console": counters_match,
                "cycles_eq_session": cycles_match,
                "ttft_eq_step0": ttft_eq_step0,
                "session_minus_last_elapsed": tail,
                "formula_recheck": {"ok": f_ok, "mean": f_mean, "abs_error": f_err,
                                    "di_len_ok": di_ok, "x100_self_ok": self_ok},
                "top_status_tokens_match": top_tokens_match,
                "top_status_counts_match": top_counts_match,
                "top_status_console_match": top_console_match,
            },
        })
        console_checks.append({"case_id": cid, "console_bytes": len(con_bytes),
                               "console_sha256": con_sha,
                               "native_line_count": len(pc["native_lines"]),
                               "kinds": {k: sum(1 for l in pc["native_lines"] if k in l)
                                         for k in ("CPU_BEGIN", "CPU_COMPLETE", "CPU status", "TOKEN", "OPERATOR")}})

    # ---- 校验 3：横切一致性（同 token 序列 / 同题面）----
    def group_by(keyfn):
        g = {}
        for r in rows:
            g.setdefault(keyfn(r), []).append(r)
        return g
    metrics = ["ttft_cycles", "per_token_decode_x100", "session_cycles",
               "op1_cycles", "op2_cycles", "op3_cycles", "sigma_op_cycles",
               "instructions", "ibus_bytes", "dbus_bytes", "dma_bytes"]
    tok_groups = []
    for k, grp in sorted(group_by(lambda r: r["tokens"]).items(), key=lambda kv: kv[1][0]["case_id"]):
        if len(grp) < 2:
            continue
        per = {}
        for m in metrics:
            vals = [r[m] for r in grp]
            per[m] = {"values": vals, "all_equal": len(set(vals)) == 1,
                      "spread": (max(vals) - min(vals))}
        tok_groups.append({"tokens": k, "case_ids": [r["case_id"] for r in grp], "metrics": per})
    q_groups = [{"question": q, "case_ids": [r["case_id"] for r in grp]}
                for q, grp in group_by(lambda r: r["question_sha256"]).items() if len(grp) > 1]
    crosscheck = {"same_token_seq_groups": tok_groups, "same_question_groups": q_groups,
                  "n_questions": len(set(r["question_sha256"] for r in rows))}

    # ---- 落盘 ----
    with (TD / "parent-12.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r[c] for c in COLS})
    (TD / "raw" / "parent12.json").write_text(json.dumps(
        {"workroot": str(WORKROOT), "frozen_dir": str(FROZEN.relative_to(WORKROOT)),
         "columns": COLS, "cases": raw_cases}, ensure_ascii=False, indent=1), encoding="utf-8")
    (TD / "raw" / "formula-recheck.json").write_text(json.dumps(
        {"definition": "per_token_decode = mean(decode_intervals_cycles); tolerance 0.005",
         "sealed_variants": sealed_rows, "sealed_all_ok": sealed_all_ok},
        ensure_ascii=False, indent=1), encoding="utf-8")
    (TD / "raw" / "console-checks.json").write_text(json.dumps(
        console_checks, ensure_ascii=False, indent=1), encoding="utf-8")
    (TD / "raw" / "crosscheck.json").write_text(json.dumps(
        crosscheck, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- 自检 ----
    fails = []
    if len(rows) != 12:
        fails.append("row count %d != 12" % len(rows))
    for r in rows:
        if [r["case_id"]] != ["%02d" % int(r["case_id"])]:
            fails.append("bad case_id")
        if r["n_tokens"] != len(r["tokens"].split("|")):
            fails.append(r["case_id"] + " token count mismatch")
        if len(r["decode_intervals"].split("|")) != r["n_tokens"] - 1:
            fails.append(r["case_id"] + " intervals != n_tokens-1")
        if r["per_token_decode_x100"] is None:
            fails.append(r["case_id"] + " x100 missing")
        if sha_bytes((TD / "questions" / (r["case_id"] + ".txt")).read_bytes()) != r["question_sha256"]:
            fails.append(r["case_id"] + " question sha mismatch")
        if not (TD / "console-lines" / (r["case_id"] + ".txt")).read_text(encoding="utf-8").strip():
            fails.append(r["case_id"] + " console-lines empty")
    print("cases=%d  sealed_variants=%d all_ok=%s" % (len(rows), len(sealed_rows), sealed_all_ok))
    for s in sealed_rows:
        print("  sealed %-12s ok=%-5s err=%.6f  ttft_eq_step0=%s session_eq_last=%s tail=%s" % (
            s["variant"], s["ok"], (s["abs_error"] if s["abs_error"] is not None else -1.0),
            s["console_side_checks"]["ttft_eq_step0"],
            s["console_side_checks"]["session_eq_last_elapsed"],
            s["console_side_checks"]["tail_cycles"]))
    print("console_sha_ok=%d/12  tokens_match=%d/12  ops_match=%d/12  counters_match=%d/12  cycles_eq_session=%d/12  ttft_eq_step0=%d/12  formula_ok=%d/12" % (
        sum(1 for c in raw_cases if c["checks"]["console_sha256_ok"]),
        sum(1 for c in raw_cases if c["checks"]["tokens_match_console"]),
        sum(1 for c in raw_cases if c["checks"]["ops_match_console"]),
        sum(1 for c in raw_cases if c["checks"]["counters_match_console"]),
        sum(1 for c in raw_cases if c["checks"]["cycles_eq_session"]),
        sum(1 for c in raw_cases if c["checks"]["ttft_eq_step0"]),
        sum(1 for c in raw_cases if c["checks"]["formula_recheck"]["ok"])))
    print("top_status tokens/counts/console match: %d/%d/%d" % (
        sum(1 for c in raw_cases if c["checks"]["top_status_tokens_match"]),
        sum(1 for c in raw_cases if c["checks"]["top_status_counts_match"]),
        sum(1 for c in raw_cases if c["checks"]["top_status_console_match"])))
    print("tails:", [c["checks"]["session_minus_last_elapsed"] for c in raw_cases])
    print("same_token_groups=%d same_question_groups=%d distinct_questions=%d" % (
        len(tok_groups), len(q_groups), crosscheck["n_questions"]))
    for g in tok_groups:
        print("  group", ",".join(g["case_ids"]), "tokens=" + g["tokens"],
              "equal_metrics=%d/%d" % (sum(1 for m in metrics if g["metrics"][m]["all_equal"]), len(metrics)))
    print("SELF_CHECK_FAILS:", fails if fails else "none")
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(main())
