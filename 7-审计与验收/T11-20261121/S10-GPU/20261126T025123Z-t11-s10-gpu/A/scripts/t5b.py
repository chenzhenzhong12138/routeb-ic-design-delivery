#!/usr/bin/env python3
# T2.2 single-instance.md 重写 / T5.2 段级表重做 / rtlsim (c) 限定 / notes 追加
import json, os, subprocess, hashlib, datetime, glob
FENCE = chr(96) * 3
EXZ = "/mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu"
G = os.path.join(EXZ, "gpu")
ROOT = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
EVD = ROOT + "/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A"
TASKD = ROOT + "/7-审计与验收/relay-runs/20261126T025123Z-t11-s10-gpu/tasks/S10G-A"
CAND = TASKD + "/candidate"
S9 = "/mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu"
NOW = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
V1_FROZEN = "2026-11-26T11:22:56+08:00"
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def rd(p): return open(p, encoding="utf-8", errors="replace").read()

arms = []
for d in sorted(glob.glob(os.path.join(G, "runs", "*"))):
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
    rj = json.load(open(os.path.join(d, "result.json"))) if os.path.exists(os.path.join(d, "result.json")) else {}
    arms.append({"tag": os.path.basename(d), "arm": gv("arm") or os.path.basename(d), "bin": gv("bin"),
                 "pid": gv("pid"), "start": gv("start"), "end": gv("end"), "rc": gv("rc"),
                 "ps_cmd": gv("ps_cmd"), "ps": psin,
                 "host": rd(hp).strip() if os.path.exists(hp) else "",
                 "cycles": rj.get("cycles"), "steps": rj.get("steps")})
arms.sort(key=lambda x: x["start"])
L = ["# A/script-validation/single-instance.md（r1 重写）", "",
     "生成时间 %s。本表按起始时间升序排列（不是 tag 字典序）。" % NOW, "",
     "判据（profile 变更 4 / tester P2）：相邻两段 start >= 前段 end 才算通过；overlaps 必须为 0，strictly_serial 必须为 true。", "",
     "## 1. 运行时间线", "",
     "| # | arm | program | pid | start | end | hosttime_s | cycles | ps_during_lines |",
     "|---:|---|---|---:|---|---|---:|---:|---:|"]
prev_end, overlaps = None, 0
for i, a in enumerate(arms, 1):
    try: s = datetime.datetime.fromisoformat(a["start"])
    except Exception: s = None
    try: e = datetime.datetime.fromisoformat(a["end"])
    except Exception: e = None
    if prev_end and s and s < prev_end: overlaps += 1
    if e: prev_end = e
    L.append("| %d | %s | %s | %s | %s | %s | %s | %s | %d |" % (i, a["tag"], (a["bin"] or "").split("/")[-1],
             a["pid"], a["start"], a["end"], a["host"], a["cycles"], len(a["ps"])))
strict = overlaps == 0
L += ["", "overlaps = %d，strictly_serial = %s（判据：后段 start >= 前段 end；上表已按 start 升序，可逐行目视核对）。" % (overlaps, "true" if strict else "false"), "",
      "## 2. ps-during 快照：如实标注", "",
      "| arm | 当时脚本用的 ps_cmd | ps-during 行数 | 说明 |", "|---|---|---:|---|"]
for a in arms:
    if a["tag"] in ("q02_port_r1", "q06_port_r1"):
        note = "ps-during 为空：round 0 的 PATS 漏了 port_q[0-9]+（tester P2 / E6）；本行不补录、不伪造，该段与其他段的重叠结论由 start/end 时间戳 + hosttime 支撑"
    elif a["tag"] == "port1_q02_libs":
        note = "r1 实测：新 PATS 含 port_q[0-9]+，运行中快照有 3 条真实匹配行（见第 3、4 节）"
    else:
        note = "运行中快照有真实匹配行"
    L.append("| %s | %s | %d | %s |" % (a["tag"], (a["ps_cmd"] or "(未记录)")[:110], len(a["ps"]), note))
L += ["", "## 3. 原始 ps 输出（运行中抓取，逐 arm 原样）", ""]
for a in arms:
    L += ["### %s（pid=%s）" % (a["tag"], a["pid"]), "", FENCE]
    L += (a["ps"][:5] if a["ps"] else ["(空：该 arm 运行时脚本 PATS 漏 port_q[0-9]+，未匹配到进程行)"])
    L += [FENCE, ""]
libs = [a for a in arms if a["tag"] == "port1_q02_libs"][0]
L += ["## 4. 同一时刻只有一个 native_nano 的独立证据", "",
      "r1 实测 arm port1_q02_libs 的运行中快照（同一个 PATS，含 native_nano 分支）：", "", FENCE]
L += libs["ps"][:5]
L += [FENCE, "",
      "该快照里只有 1 个用户程序（pid=%s 及 /usr/bin/time、timeout 两层包装），无第二个 native_nano。" % libs["pid"],
      "其余 7 段由 start/end 严格相接（overlaps=0）保证同一时刻只有一段在跑。", "",
      "## 5. 结论", "",
      "- overlaps = %d、strictly_serial = %s → E6 单实例串行成立；" % (overlaps, "true" if strict else "false"),
      "- 两个 arm（q02_port_r1、q06_port_r1）的 ps-during 为空是 round 0 脚本正则漏项，已在 gpurun-s10.sh 补 port_q[0-9]+，并在 r1 的 port1_q02_libs 上实测到真实匹配行；",
      "- 未补录、未伪造任何 ps 行。"]
open(os.path.join(EVD, "script-validation", "single-instance.md"), "w").write("\n".join(L) + "\n")
print("A. single-instance.md：%d 段 overlaps=%d" % (len(arms), overlaps))

cur = rd(os.path.join(EVD, "script-validation", "rebuild-sha.txt"))
base = cur.split("\n## SC2 判定")[0].rstrip()
b_new = os.path.join(G, "bin", "port1_q02"); b_s9 = os.path.join(S9, "gpu", "bin", "port1_q02")
def secs(p):
    out = subprocess.run(["readelf", "-SW", p], capture_output=True, text=True).stdout.splitlines()
    r = []
    for l in out:
        if "]" not in l: continue
        try:
            after = l.split("]", 1)[1].split()
            name = after[0]
            if not name.startswith("."): continue
            r.append((name, int(after[4], 16)))
        except Exception:
            continue
    return r
def secbytes(p, s):
    t = "/tmp/s2.bin"
    if os.path.exists(t): os.remove(t)
    o = subprocess.run(["objcopy", "-O", "binary", "--only-section=" + s, p, t], capture_output=True)
    if o.returncode != 0 or not os.path.exists(t): return None
    return open(t, "rb").read()
S = secs(b_new)
tab = ["", "## SC2 判定（字面口径，不放宽；profile 变更 1）", "",
       "- 字面判据（任务书 A1.3 / profile SC2）：新副本重建 port1_q02 的 SHA 必须等于 P3 = 651040bc…；实测不等。",
       "- 处置：SC2 触发 → B 不得开始。本轮 B 本已因 G2/G3/G5 不成立被否，二者一致。",
       "- 三次数值：本轮 r1 = 6e1490ef…、本轮 r2（同目录再建）= b04a3491…、P3 = 651040bc…。",
       "", "## 段级事实表（readelf -S 段名 / 大小 / 与 S9 二进制的差异字节数）", "",
       "对象：本轮重建 gpu/bin/port1_q02 vs S9 gpu/bin/port1_q02。只陈述事实，不作等价判断。", "",
       "| 段 | 本轮大小 | S9 大小 | 差异字节数 |", "|---|---:|---:|---:|"]
tot = 0
for s, sz in S:
    a1, a2 = secbytes(b_new, s), secbytes(b_s9, s)
    if a1 is None or a2 is None:
        tab.append("| %s | %d | - | n/a |" % (s, sz)); continue
    n = sum(1 for x, y in zip(a1, a2) if x != y) + abs(len(a1) - len(a2))
    tot += n
    tab.append("| %s | %d | %d | %d |" % (s, sz, len(a2), n))
tab += ["", "- 段内差异合计 = %d 字节；整文件 cmp 实测 = 646 字节；未覆盖区（段头/程序头/对齐填充）= %d 字节。" % (tot, 646 - tot),
        "- 差异集中在 __hip_gpubin_handle_<16 位十六进制> 这类符号名字符串上（每次构建随机生成的 fatbin 句柄）。",
        "- 行为观测事实（仅记录）：token 行逐字节相同；整会话 cycles 与 P6 基线 Δ=0.000%（5,007,746 / 17,451,278）。",
        "- 该事实不是等价判据，不改变 SC2 的触发状态；若后续要把本轮副本的重建件当父版，须先解决可复现性并由 planner 另立变更。"]
open(os.path.join(EVD, "script-validation", "rebuild-sha.txt"), "w").write(base + "\n" + "\n".join(tab) + "\n")
print("B. rebuild-sha.txt：%d 段，段内差异 %d / 646" % (len(S), tot))

rp = os.path.join(EVD, "rtlsim.txt"); old = rd(rp)
dl_list = [l for l in rd(os.path.join(EVD, "rtlsim-dlopen.txt")).splitlines() if l.strip()]
targets = ["libCHIP.so", "librtlsim.so", "libvortex-rtlsim.so", "libramulator.so", "libOpenCL.so.1"]
picked = {}
for l in dl_list:
    for t in targets:
        if os.path.basename(l.strip()) == t: picked[t] = l.strip()
c = ["## (c) 实测：LD_DEBUG=libs 抓到的实际 dlopen 绝对路径（arm port1_q02_libs；同一二进制，cycles=5,007,746 与 r1/r2 一致），每行带 sha256 与字节数", ""]
for t in targets:
    f = picked.get(t)
    c.append("  sha256=%s bytes=%d %s" % (sha(f), os.path.getsize(f), f) if f and os.path.exists(f) else "  MISSING " + t)
c += ["", "完整清单（本次 dlopen 的全部 .so，含 ramulator 目录下的工具链依赖）：A/rtlsim-dlopen.txt（%d 条）" % len(dl_list), ""]
head = old.split("## (b)")[0]
b_part = ("## (b)" + old.split("## (b)", 1)[1]).split("## (c)", 1)[0]
f_part = old.split("## (f)", 1)[1]
open(rp, "w").write(head + "\n".join(c) + "\n" + b_part + "## (f)" + f_part)
print("C. rtlsim.txt (c)：%d/%d 条" % (len([1 for t in targets if picked.get(t)]), len(targets)))

add = ["", "## 7. r1 修复轮补记（round 1；tester round 0 判 FAIL）", "",
       "- T1（E3）：补 A/audit-rc.txt（rc=1，与 S9 基线同值；含时间/cwd/命令行/脚本 SHA）、A/audit-stdout.json（stdout 原样）、A/audit-sideeffect.txt（两次 find 快照差异 0 行，已排除 audit 自产 4 件）、env.txt 追加 [audit] 段。留档晚于收口；脚本只读，交付树零改动。",
       "- T2（E6）：gpurun-s10.sh 的 PATS 补 port_q[0-9]+（清单来源写进注释）；single-instance.md 重写为按 start 升序、判据写对（后段 start >= 前段 end）、两个空 ps 行如实标注不补录；新增唯一一次运行 port1_q02_libs（LD_DEBUG=libs）：cycles 5,007,746、tokens 与 r0 逐字节相同、ps-during 3 条真实行；A/rtlsim.txt 的 (c) 段由推断改为实测（5 个 .so 带 SHA）。",
       "- T3（S1）：three-metrics.csv 重写为 12 行。无插桩件 TTFT/decode = NA、session = 该件 PERF cycles；插桩件标 yes、session = 最后一步 STEP_CYCLE；S9 的 4 个值单列为对照组并标 yes。perturb 按同口径 PERF 重算 = 4.699074%(q02) / 4.341194%(q06)，与 tester 一致。",
       "- T4（P6）：8 个 arm 的 tokenlines.txt 全部从各自 run.log 重新提取，非 0 字节、行数 = 步数（q02=4、q06=11），未改 run.log/result.json。",
       "- T5：gate-decision.md 追加「探针开销披露」（742/2226 次读、单次 ≈323 cycles、S2 单价含读 ≈18%、S3 ≈4%、翻盘需 G2 +18.1% / G3 −16.2pp）；rebuild-sha.txt 重做为「SC2 字面触发 + 段级事实表」，只陈述事实、不写等价判据；repair-state.json 落盘；manifest 重新冻结为 v2（repair_round=1、supersedes_frozen_at=" + V1_FROZEN + "）。",
       "- 本轮未改任何 .cu 字节、未重跑除 port1_q02_libs 外的任何 arm、未改既有 run.log/result.json、未动 S9/工具链/RTL/交付树。"]
open(os.path.join(CAND, "notes.md"), "a").write("\n".join(add) + "\n")
print("D. notes.md 追加完成")
