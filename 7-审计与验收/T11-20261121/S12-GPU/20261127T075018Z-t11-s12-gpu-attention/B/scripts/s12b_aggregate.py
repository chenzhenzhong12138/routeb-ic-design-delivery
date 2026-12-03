#!/usr/bin/env python3
# S12G-B 汇总：build.csv / onecut-vs-s11.diff / three-metrics.csv / gate-numbers.json
import json, hashlib, os, re, difflib, subprocess
R = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
EVD = R + "/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B"
EXZ = "/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"
S11B = R + "/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne/B"
TASK = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261127T075018Z-t11-s12-gpu-attention"

def sha(p):
    return hashlib.sha256(open(p,"rb").read()).hexdigest()

anchor = {"02": {"cycles": 4983099, "instrs": 507538}, "06": {"cycles": 17286552, "instrs": 1747803}}
runs = ["ctrl_q02", "cand_q02", "ctrl_q02/rep2", "cand_q02/rep2",
        "ctrl_q06", "cand_q06", "ctrl_q06/rep2", "cand_q06/rep2"]
res = {}
for tag in runs:
    p = EVD + "/runs/" + tag + "/result.json"
    res[tag] = json.load(open(p)) if os.path.exists(p) else {"tag": tag, "missing": True}

# three-metrics.csv
rows = ["task,question,arm,run,cycles_uninstrumented,instrs,ipc,ttft,decode,host_seconds,exit,tokens"]
for tag in runs:
    d = res[tag]
    q = "q02" if "q02" in tag else "q06"
    arm = "ctrl" if tag.startswith("ctrl") else "cand"
    rep = "rep2" if tag.endswith("rep2") else "rep1"
    toks = " ".join(str(x) for x in d.get("tokens", []))
    rows.append("S12-GPU,%s,%s,%s,%s,%s,%s,NA,NA,%s,%s,\"%s\"" % (
        q, arm, rep, d.get("cycles"), d.get("instrs"), d.get("ipc"),
        d.get("host_seconds"), d.get("exit"), toks))
open(EVD + "/three-metrics.csv", "w").write("\n".join(rows) + "\n")

# onecut-vs-s11.diff（控制源码 = S11 未改源码；候选源码 = A 冻结）
srcbase = S11B + "/src/"
out = []
for f, ctrl, cand in [("q02", EXZ + "/src/ctrl/ctrl_s12_q02.cu", EVD + "/../A/candidate/src/cand_q02_s12.cu"),
                      ("q06", EXZ + "/src/ctrl/ctrl_s12_q06.cu", EVD + "/../A/candidate/src/cand_q06_s12.cu")]:
    a = open(ctrl, encoding="utf-8").read().splitlines()
    b = open(cand, encoding="utf-8").read().splitlines()
    d = list(difflib.unified_diff(a, b, fromfile="ctrl_s12_" + f + ".cu (S11 未改源码)",
                                  tofile="cand_" + f + "_s12.cu (A 冻结候选)", lineterm="", n=3))
    out.append("### " + f + "  hunks=%d added=%d removed=%d" % (
        sum(1 for l in d if l.startswith("@@")),
        sum(1 for l in d if l.startswith("+") and not l.startswith("+++")),
        sum(1 for l in d if l.startswith("-") and not l.startswith("---"))))
    out.extend(d)
open(EVD + "/onecut-vs-s11.diff", "w").write("\n".join(out) + "\n")

# build.csv
def log_get(log, key):
    for line in open(log, encoding="utf-8", errors="replace"):
        if line.startswith(key):
            return line.split("=", 1)[1].strip() if "=" in line else line.strip()
    return ""
def log_cmd(log):
    for line in open(log, encoding="utf-8", errors="replace"):
        if line.startswith("CMD_VERBATIM: "):
            return line[len("CMD_VERBATIM: "):].strip()
    return ""
bins = [
    ("ctrl_q02", "control(S11 未改源码，B 重建)", EVD + "/raw/build-ctrl-q02.log", EXZ + "/bin/b/ctrl_s12_q02", EXZ + "/src/ctrl/ctrl_s12_q02.cu", ""),
    ("ctrl_q06", "control(S11 未改源码，B 重建)", EVD + "/raw/build-ctrl-q06.log", EXZ + "/bin/b/ctrl_s12_q06", EXZ + "/src/ctrl/ctrl_s12_q06.cu", ""),
    ("cand_s12_q02", "candidate(A 冻结件，字节相同副本)", "", EXZ + "/bin/b/cand_s12_q02", EVD + "/../A/candidate/src/cand_q02_s12.cu", "d4336ea45d726793d2e57531d49a90d19a9c4c7e2be9137904a93f03d0216c1e"),
    ("cand_s12_q06", "candidate(A 冻结件，字节相同副本)", "", EXZ + "/bin/b/cand_s12_q06", EVD + "/../A/candidate/src/cand_q06_s12.cu", "024ba3f769c1fad68777a5a60d791b7c4f984f3d8767e4d5ada5db047a885cf2"),
]
cb = ["# S12G-B build.csv · 控制臂重建 + 候选臂复用 A 冻结件",
      "# 编译命令逐字取 A manifest build_command（= S11 B/build.csv 第 8 列），只换源码名/输出名",
      "# 镜像 sha q02=916941cb...a3b34fda q06=94d74347...7976d96（本轮实测见 B/raw/identity-raw.txt）",
      "name,role,rc,bin_bytes,bin_sha256,src_sha256,cucc_cmd_verbatim"]
for name, role, log, b, s, frozen in bins:
    rc = log_get(log, "BUILD_RC=") if log else "N/A(未重编)"
    if log:
        cmd = log_cmd(log)
    else:
        cmd = ("/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/bin/cucc ... -O2 -I. " +
               os.path.basename(s) + " -o bin/b/" + name + " -L/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu -l:libOpenCL.so.1 -lpthread"
               "  # 见 A/candidate/build-q" + ("02" if "02" in name else "06") + ".log 的逐字命令")
    cb.append('%s,"%s",%s,%d,%s,%s,"%s"' % (name, role, rc, os.path.getsize(b), sha(b), sha(s), cmd))
open(EVD + "/build.csv", "w").write("\n".join(cb) + "\n")

# 逐位比对：控制/候选 vs S11 冻结基线（tokenlines = token + hidden + logits 同一行）
def lines(p):
    return [l.rstrip("\n") for l in open(p, encoding="utf-8", errors="replace") if l.startswith("STUDENT_NATIVE_TOKEN")]
base = {"q02": S11B + "/runs-r1/cand_q02/tokenlines.txt", "q06": S11B + "/runs-r1/cand_q06/tokenlines.txt"}
cmp = {}
for tag in runs:
    q = "q02" if "q02" in tag else "q06"
    p = EVD + "/runs/" + tag + "/tokenlines.txt"
    if not os.path.exists(p):
        cmp[tag] = {"missing": True}; continue
    got, ref = lines(p), lines(base[q])
    first = next((i for i in range(min(len(got), len(ref))) if got[i] != ref[i]), None)
    cmp[tag] = {"n_got": len(got), "n_ref": len(ref), "bitwise_equal": got == ref,
                "first_mismatch_step": first,
                "sha_got": sha(p), "sha_ref": sha(base[q])}
    # token 序列
    tk = lambda ls: [int(re.search(r"token=(\d+)", l).group(1)) for l in ls]
    cmp[tag]["tokens_got"] = tk(got); cmp[tag]["tokens_ref"] = tk(ref)
# 控制 vs 候选（同题同 rep 位置）
for q in ("q02", "q06"):
    a = cmp.get("ctrl_" + q, {}).get("sha_got"); b = cmp.get("cand_" + q, {}).get("sha_got")
    cmp["ctrl_vs_cand_" + q + "_bitwise"] = (a == b)

# 周期统计
def cy(tag):
    return res.get(tag, {}).get("cycles")
stats = {}
for q, an in (("q02", "02"), ("q06", "06")):
    c = [cy("ctrl_" + q), cy("ctrl_" + q + "/rep2")]
    a = [cy("cand_" + q), cy("cand_" + q + "/rep2")]
    if None in c or None in a:
        stats[q] = {"missing": True}; continue
    cmin, cmax = min(c), max(c); amin, amax = min(a), max(a)
    spread = max(cmax - cmin, amax - amin)
    dmin = min(x - y for x in a for y in c)
    dmax = max(x - y for x in a for y in c)
    best = min(a) - min(c)
    stats[q] = {"ctrl": c, "cand": a, "ctrl_min": cmin, "cand_min": amin,
                "ctrl_spread": cmax - cmin, "cand_spread": amax - amin,
                "max_pair_spread": spread, "two_x_spread": 2 * spread,
                "delta_min_pct": round(100.0 * dmin / min(c), 4),
                "delta_max_pct": round(100.0 * dmax / max(c), 4),
                "delta_best_pct": round(100.0 * best / cmin, 4),
                "delta_best_cycles": best,
                "anchor_dev_ctrl_pct": round(100.0 * (min(c) - anchor[an]["cycles"]) / anchor[an]["cycles"], 4),
                "g3_holds": abs(best) > 2 * spread,
                "instrs_ctrl": [res["ctrl_" + q]["instrs"], res["ctrl_" + q + "/rep2"]["instrs"]],
                "instrs_cand": [res["cand_" + q]["instrs"], res["cand_" + q + "/rep2"]["instrs"]],
                "host_ctrl": [res["ctrl_" + q]["host_seconds"], res["ctrl_" + q + "/rep2"]["host_seconds"]],
                "host_cand": [res["cand_" + q]["host_seconds"], res["cand_" + q + "/rep2"]["host_seconds"]]}
out = {"runs": {k: res[k] for k in runs}, "bitwise": cmp, "stats": stats}
json.dump(out, open(EVD + "/raw/gate-numbers.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({"bitwise": {k: {kk: vv for kk, vv in v.items() if kk != "tokens_got" and kk != "tokens_ref"} if isinstance(v, dict) else v for k, v in cmp.items()}, "stats": stats}, indent=1, ensure_ascii=False))
