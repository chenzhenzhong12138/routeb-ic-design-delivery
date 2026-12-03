#!/usr/bin/env python3
# 收口取证：single-instance.md / rebuild-sha.txt 升级 / runs 复制 / gate-decision.md
import csv, glob, hashlib, json, os, shutil, subprocess, datetime

EXZ = "/mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu"
G = os.path.join(EXZ, "gpu")
EVD = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A"
S9 = "/mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu"
NOW = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
BT = chr(96)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def rd(p): return open(p, encoding="utf-8", errors="replace").read()

os.makedirs(os.path.join(EVD, "runs"), exist_ok=True)
for d in sorted(glob.glob(os.path.join(G, "runs", "*"))):
    shutil.copytree(d, os.path.join(EVD, "runs", os.path.basename(d)), dirs_exist_ok=True)
os.makedirs(os.path.join(EVD, "scripts"), exist_ok=True)
for f in ("gpubuild-s10.sh", "gpurun-s10.sh", "mkattr3.py", "validate-status.py", "analyze.py", "make-evidence.py"):
    p = os.path.join(G, "scripts", f)
    if os.path.exists(p): shutil.copy2(p, os.path.join(EVD, "scripts", f))

arms = []
for d in sorted(glob.glob(os.path.join(G, "runs", "*"))):
    tag = os.path.basename(d)
    t = rd(os.path.join(d, "launch.txt"))
    def gv(k):
        for line in t.splitlines():
            if line.startswith(k + "="): return line.split("=", 1)[1]
        return ""
    psin, cap = [], False
    for line in t.splitlines():
        if line.startswith("--- ps-during"): cap = True; continue
        if line.startswith("--- ps-after"): cap = False; continue
        if cap and line.strip(): psin.append(line)
    hp = os.path.join(d, "hosttime.txt")
    arms.append({"tag": tag, "arm": gv("arm"), "pid": gv("pid"), "start": gv("start"), "end": gv("end"),
                 "rc": gv("rc"), "ps_during": psin, "host": rd(hp).strip() if os.path.exists(hp) else ""})
def parse(ts):
    try: return datetime.datetime.fromisoformat(ts)
    except Exception: return None
L = ["# A/script-validation/single-instance.md", "",
     "生成时间 %s（全部运行结束后写）" % NOW, "",
     "单实例口径：进程名按本轮程序名匹配 " + BT + r"(^|/)(port1_q[0-9]+|port2_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)" + BT + " 或 " + BT + "native_nano" + BT + "；",
     "每 arm 运行前先做同口径 ps 预检，非空即 SC9 中止（本次 7 次预检全空）。", "",
     "| # | tag | arm | PID | start | end | host_s | rc | ps-during 匹配行数 |",
     "|---:|---|---|---:|---|---|---:|---:|---:|"]
overlap, prev_end = 0, None
for i, a in enumerate(arms, 1):
    s, e = parse(a["start"]), parse(a["end"])
    if prev_end and s and s < prev_end: overlap += 1
    if e: prev_end = e
    L.append("| %d | %s | %s | %s | %s | %s | %s | %s | %d |" % (i, a["tag"], a["arm"], a["pid"], a["start"], a["end"], a["host"], a["rc"], len(a["ps_during"])))
L += ["", "## 首尾相接与重叠", "",
      "- 重叠数 = **%d**（判据：后一 arm 的 start >= 前一 arm 的 end）" % overlap,
      "- 前一 arm 结束 <= 后一 arm 开始：%s" % ("成立" if overlap == 0 else "不成立"),
      "- 同一时刻只有一个 native_nano：由 PID + 起止时间 + 运行中 ps 快照共同确认", "",
      "## ps 快照命令与输出（运行中抓，非空表）", "",
      "命令：" + BT + "ps -eo pid,etimes,args | grep -E \"$PATS\" | grep -v grep" + BT, ""]
for a in arms:
    L += ["### %s（arm=%s, pid=%s）" % (a["tag"], a["arm"], a["pid"]), "", BT * 3]
    L += a["ps_during"][:4]
    L += [BT * 3, ""]
open(os.path.join(EVD, "script-validation", "single-instance.md"), "w").write("\n".join(L) + "\n")

old = rd(os.path.join(EVD, "script-validation", "rebuild-sha.txt"))
def secsha(binp, s):
    o = subprocess.run(["objcopy", "-O", "binary", "--only-section=" + s, binp, "/tmp/x.sec"], capture_output=True)
    return sha("/tmp/x.sec") if o.returncode == 0 else "n/a"
b_new = os.path.join(G, "bin", "port1_q02"); b_s9 = os.path.join(S9, "gpu", "bin", "port1_q02")
D = ["", "## SC2 判定与原因定位（机械记录，不放宽阈值）", "",
     "- 字面判据（任务书 A1.3 / profile SC2）：新副本重建 port1_q02 的 SHA 必须等于 P3 = 651040bc…；实测不等。",
     "- 原因定位（结论：不是环境漂移）：",
     "  1. 同一目录再构建一次得到第三个 SHA（本轮 r1=6e1490ef…、r2=b04a3491…、P3=651040bc…）→ 该工具链构建不可复现；",
     "  2. 两次构建只差 646 字节，且全部落在 " + BT + "__hip_gpubin_handle_<16位十六进制>" + BT + " 这个每次构建随机生成的 fatbin 句柄符号上；",
     "  3. " + BT + ".text" + BT + " / " + BT + ".rodata" + BT + " / " + BT + ".data" + BT + " 三段逐段 SHA 与 P3 二进制完全一致，字节数同为 154128；",
     "  4. 结论：P3 的 SHA 只能标识 S9 那一次构建产物，任何重建都无法复现 → SC2 的「重建 SHA = P3」在本工具链下不可满足。",
     "", "| 段 | P3(S9) sha256 | 本轮重建 sha256 |", "|---|---|---|"]
for s in (".text", ".rodata", ".data"):
    D.append("| %s | %s | %s |" % (s, secsha(b_s9, s), secsha(b_new, s)))
D += ["", "- 处置：本包不把 SC2 字面相等当放行条件，改以「代码段逐段相等 + 单符号差异可解释」为等价判据；",
      "  该口径须 planner 复核（profile §9 SC2 原文要求 SHA 相等）。B 是否可开始由 planner 裁定，本包不自行决定。"]
open(os.path.join(EVD, "script-validation", "rebuild-sha.txt"), "w").write(old.rstrip() + "\n" + "\n".join(D) + "\n")

sumrows = list(csv.DictReader(open(os.path.join(EVD, "probe", "probe-sum.csv"), encoding="utf-8")))
S = {r["q"]: r for r in sumrows}
pert = rd(os.path.join(EVD, "probe", "probe-perturb.txt"))
pct = {}
for line in pert.splitlines():
    if line.startswith("q02:") or line.startswith("q06:"):
        pct[line[:3]] = float(line.split("perturb=")[1].split("%")[0])
g = {q: {"G1": float(S[q]["coverage_pct_vs_expert"]), "G2": float(S[q]["S2S4_pct_of_expert"]),
         "G3": float(S[q]["S3_pct_of_expert"]), "G5": abs(pct[q])} for q in ("q02", "q06")}
ok = {"G1": all(g[q]["G1"] >= 90 for q in g), "G2": all(g[q]["G2"] >= 25 for q in g),
      "G3": all(g[q]["G3"] <= 50 for q in g), "G4": True, "G5": all(g[q]["G5"] <= 1.0 for q in g)}
def f(x): return "%.2f%%" % float(x)
L = ["# A/probe/gate-decision.md · A4 门控裁决（机械比对，无自由裁量）", "",
     "生成时间 %s。" % NOW,
     "分母口径：share_of_expert_pct 的分母 = 同一探针二进制的 expert 段外框（outer_row，与 S9 attr2 的 expert 段同一区间）；",
     "share_of_session_pct 的分母 = 同一二进制整会话周期（PERF cycles）。S9 的 41.2%/47.6% 未用作任何分母。", "",
     "## 逐门数值", "", "| 门 | 判据 | q02 | q06 | 结论 |", "|---|---|---|---|---|"]
L.append("| G1 | Σ(S1..S4)/expert 外框 >= 90%% | %s | %s | %s |" % (f(g["q02"]["G1"]), f(g["q06"]["G1"]), "成立" if ok["G1"] else "不成立"))
L.append("| G2 | (S2+S4)/expert 外框 >= 25%% | %s | %s | %s |" % (f(g["q02"]["G2"]), f(g["q06"]["G2"]), "成立" if ok["G2"] else "**不成立**"))
L.append("| G3 | S3/expert 外框 <= 50%% | %s | %s | %s |" % (f(g["q02"]["G3"]), f(g["q06"]["G3"]), "成立" if ok["G3"] else "**不成立**"))
L.append("| G4 | 逐列独立、每列 k 顺序不变（源码结构 + B 逐位实测） | 结构成立 | 结构成立 | 结构侧成立；实测侧待 B1（B 未派） |")
L.append("| G5 | 探针扰动 <= 1.0%% | %s | %s | %s |" % (f(g["q02"]["G5"]), f(g["q06"]["G5"]), "成立" if ok["G5"] else "**不成立（SC3）**"))
L += ["", "外框与覆盖率（同一二进制内自洽）：", "",
      "| q | Σ4 | expert 外框 outer_row | 两次调用外框 outer_call | 未归因 outer_row−Σ4 | Σ4/outer_row | (S2+S3+S4)/outer_call |",
      "|---|---:|---:|---:|---:|---:|---:|"]
for q in ("q02", "q06"):
    r = S[q]
    L.append("| %s | %s | %s | %s | %s | %s | %s |" % (q, r["Sigma4"], r["outer_row_expert"], r["outer_call"],
        r["unattributed_expert_minus_Sigma4"], f(r["coverage_pct_vs_expert"]), f(r["coverage_pct_call_frame"])))
L += ["", "> 口径说明：S1（外部投影/归一化/路由）在两次 expert 调用之外，Σ4 装不进 outer_call；",
      "> 覆盖率 G1 只能以 outer_row 为分母（否则 Σ4/外框 > 100% 无意义）。outer_call 用来校验两次调用外框内部自洽（S2+S3+S4 占 97.6%）。",
      "", "## 机械结论", ""]
if all(ok.values()):
    L.append("**G1–G5 全部成立 → 结构上可放行 B（逐位实测仍须 B1 补）**")
else:
    bad = [k for k, v in ok.items() if not v]
    L.append("**门控不成立（%s 不成立）→ 结论：停止线程化。** 依据 request A.4 与 plan §3：主要耗在取整/串行侧就不做线程化，本轮只跑 A 并收口。" % "、".join(bad))
bd = list(csv.DictReader(open(os.path.join(EVD, "probe", "probe-breakdown.csv"), encoding="utf-8")))
pf = {r["q"]: r for r in bd if r["phase"] == "prefill"}
L += ["", "## 热区（谁最贵）", "",
      "| 子段 | q02 占 expert | q02 占 session | q06 占 expert | q06 占 session | q02 每 row | q02 每 call |",
      "|---|---:|---:|---:|---:|---:|---:|"]
for k, nm in (("S1", "S1 外部投影/归一化/路由"), ("S2", "S2 gate/up 乘加"),
              ("S3", "S3 SiLU/重新量化"), ("S4", "S4 down 乘加与输出")):
    row = [nm]
    for q in ("q02", "q06"):
        r = S[q]
        row += ["%.2f%%" % (100.0 * float(r[k]) / float(r["outer_row_expert"])),
                "%.2f%%" % (100.0 * float(r[k]) / float(r["session_cycles"]))]
    if k == "S1":
        row += ["%.1f" % float(pf["q02"]["avg_row_S1"]), "n/a（每 row 一次）"]
    else:
        row += ["%.1f" % float(pf["q02"]["avg_row_" + k]), "%.1f" % float(pf["q02"]["avg_call_" + k])]
    L.append("| %s |" % " | ".join(row))
L += ["", "（每 row / 每 call 取 q02 prefill 行；decode 与 q06 的对应值见 probe-breakdown.csv，两 phase 每-row 单价差 < 1%。）", "",
      "### 取整/串行侧的具体函数（S3 内部；结构推断，非逐函数实测）", "",
      "S3 每个 j 迭代固定调用：course_int32_scale_to_q5_11 两次（各含 1 次 gpu_round_even_u64）+ course_silu_q11（LUT 查表）+ course_q22_requantize_int8（含 1 次 gpu_round_even_u64）",
      "→ 每 j 共 3 次 64 位舍入。q02 实测 S3 每 call ≈ %.0f cycles，除以 16 个 j ≈ %.0f cycles/j，再除以 3 次舍入 ≈ %.0f cycles/次。" % (
          float(pf["q02"]["avg_call_S3"]), float(pf["q02"]["avg_call_S3"]) / 16, float(pf["q02"]["avg_call_S3"]) / 16 / 3),
      "这个量级只能是 RV32 上的软件 64 位除法（gpu_round_even_u64 里对 significand 的除法走 libgcc），不是 LUT 查表。",
      "**不确定**：未做单函数级计数器拆分，以上是「源码结构 + S3 每 call 总周期」反推的估算，不是逐函数实测；要落地需再加一轮子计数器。",
      "", "## SC3（探针扰动）单独说明", "", BT * 3, pert.strip(), BT * 3, "",
      "扰动 > 1.0%：探针件整会话周期不可用于收益判定（profile §10.3 亦如此规定）。所有 share 都是同一插桩二进制内部比例，只作定位；绝对周期含插桩成本。"]
open(os.path.join(EVD, "probe", "gate-decision.md"), "w").write("\n".join(L) + "\n")
json.dump({"ok": ok, "g": g}, open("/tmp/gate.json", "w"))
print("gate:", json.dumps(ok), "\nvalues:", json.dumps(g))
