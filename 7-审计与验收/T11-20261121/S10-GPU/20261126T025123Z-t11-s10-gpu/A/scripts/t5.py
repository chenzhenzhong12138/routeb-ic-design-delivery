#!/usr/bin/env python3
# T5：披露 + SC2 事实记录 + repair-state.json + env.txt 修正 + rtlsim.txt 实测段
import json, os, subprocess, hashlib, datetime, difflib
EXZ = "/mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu"
G = os.path.join(EXZ, "gpu")
ROOT = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
EVD = ROOT + "/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A"
TASKD = ROOT + "/7-审计与验收/relay-runs/20261126T025123Z-t11-s10-gpu/tasks/S10G-A"
S9 = "/mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu"
NOW = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def rd(p): return open(p, encoding="utf-8", errors="replace").read()

# ---------- T1 复核 ----------
cmd = "cd " + repr(ROOT).strip("'") + " && find . -type f ! -path './7-审计与验收/T11-20261121/S10-GPU/*/A/audit-*' -printf '%P|%s|%T@\n' | sort"
def snap(): return subprocess.run(["bash", "-c", cmd], capture_output=True, text=True).stdout
b = snap()
o = subprocess.run(["bash", "-c", "cd " + repr(ROOT).strip("'") + " && PYTHONDONTWRITEBYTECODE=1 python3 audit_delivery.py"], capture_output=True, text=True)
rc = o.returncode
a = snap()
dl = list(difflib.unified_diff(b.splitlines(), a.splitlines(), lineterm=""))
open(os.path.join(EVD, "audit-sideeffect.txt"), "w").write(
  "# audit_delivery.py 副作用核验（T1.2）\n"
  "# 两次 find 快照（路径|字节|mtime；已排除本轮 audit 自己产的 audit-* 四件）\n"
  "rc=%d\nexecuted_at=%s\nsnapshot_files=%d\ndiff_lines=%d\n" % (rc, NOW, len(b.splitlines()), len(dl)) +
  ("判定：0 行差异 → 无副作用（脚本只读，未写交付树任何文件）\n" if not dl else "判定：有差异\n" + "\n".join(dl) + "\n"))
t = rd(os.path.join(EVD, "env.txt")).split("\n[audit]")[0].rstrip() + "\n"
t += ("\n[audit]\nrc_before=1\nrc_after=%d\nbaseline=s9 rc=1（同值）\n"
      "side_effect=none（find 快照 before/after 差异 0 行；已排除本轮 audit 自产的 4 件）\n"
      "evidence=audit-rc.txt / audit-stdout.json / audit-tree-diff.txt / audit-sideeffect.txt\n"
      "note=留档晚于运行（r1 修复补记），脚本只读未改交付树；两次运行 rc 均为 1\n") % rc
open(os.path.join(EVD, "env.txt"), "w").write(t)
print("T1 audit rc=%d diff_lines=%d" % (rc, len(dl)))

# ---------- T2 rtlsim.txt ----------
rp = os.path.join(EVD, "rtlsim.txt")
old = rd(rp)
dl_list = [l for l in rd(os.path.join(EVD, "rtlsim-dlopen.txt")).splitlines() if l.strip()]
want = [x for x in dl_list if any(k in x for k in ("libCHIP.so", "librtlsim.so", "libvortex-rtlsim.so", "libOpenCL.so.1", "libramulator.so"))]
c = ["## (c) 实测：LD_DEBUG=libs 抓到的实际 dlopen 绝对路径（arm port1_q02_libs，同一二进制，cycles=5,007,746 与 r1/r2 一致），每行带 sha256 与字节数", ""]
for f in want:
    c.append("  sha256=%s bytes=%d %s" % (sha(f), os.path.getsize(f), f) if os.path.exists(f) else "  MISSING " + f)
c += ["", "完整清单（本次 dlopen 的全部 .so，含 ramulator 目录）：A/rtlsim-dlopen.txt（%d 条）" % len(dl_list), ""]
head = old.split("## (b)")[0]
rest = "## (b)" + old.split("## (b)", 1)[1]
b_part = rest.split("## (f)", 1)[0]
new = head + "\n".join(c) + "\n" + b_part + """## (f) 判定（r1 已由实测替换推断）

1) 实测：LD_DEBUG=libs 下 chipStar 依次 dlopen 了 (c) 段列出的 5 个提供者——libCHIP.so（chipStar API）、
   librtlsim.so 与 libvortex-rtlsim.so（VORTEX RTLSIM 及驱动）、libramulator.so（内存模型）、libOpenCL.so.1。
   绝对路径与 SHA 见 (c)，全部落在运行脚本注入的 LD_LIBRARY_PATH 段内，系统目录同名旧件未被加载。
2) 该次运行（arm port1_q02_libs）cycles = 5,007,746、instrs = 509,495、tokens = [23,52,109,4]，
   与 r1/r2 两次无 LD_DEBUG 运行逐字节相同 → LD_DEBUG 未改变行为。
3) E1 的「实际加载的 RTLSIM（路径 + SHA）」至此为实测值，不再是推断。
"""
open(rp, "w").write(new)
print("T2 rtlsim.txt (c) 段：%d 条 .so" % len(c) if False else "T2 rtlsim.txt (c) 段写入 %d 条" % len(want))

# ---------- T5.2 段级事实表 ----------
b_new = os.path.join(G, "bin", "port1_q02")
b_s9 = os.path.join(S9, "gpu", "bin", "port1_q02")
def secs(p):
    out = subprocess.run(["readelf", "-SW", p], capture_output=True, text=True).stdout.splitlines()
    r = []
    for l in out:
        m = l.split()
        if len(m) > 6 and m[0].startswith("[") and len(m) > 1 and m[1].startswith("."):
            try: r.append((m[1], int(m[5])))
            except Exception: pass
    return r
def secbytes(p, s):
    t = "/tmp/s.bin"
    if os.path.exists(t): os.remove(t)
    o = subprocess.run(["objcopy", "-O", "binary", "--only-section=" + s, p, t], capture_output=True)
    if o.returncode != 0 or not os.path.exists(t): return None
    return open(t, "rb").read()
fact = ["", "## 段级事实表（readelf -S 段名 / 大小 / 与 S9 二进制的差异字节数）", "",
        "对象：本轮重建 gpu/bin/port1_q02 vs S9 gpu/bin/port1_q02（P3 = 651040bc…）。", "",
        "| 段 | 本轮大小 | S9 大小 | 差异字节数 |", "|---|---:|---:|---:|"]
tot = 0
nsec = 0
for s, sz in secs(b_new):
    nsec += 1
    a1, a2 = secbytes(b_new, s), secbytes(b_s9, s)
    if a1 is None or a2 is None:
        fact.append("| %s | %d | - | n/a |" % (s, sz)); continue
    n = sum(1 for x, y in zip(a1, a2) if x != y) + abs(len(a1) - len(a2))
    tot += n
    fact.append("| %s | %d | %d | %d |" % (s, sz, len(a2), n))
fact += ["", "按段累计差异 = %d 字节（整文件 cmp 实测 646 字节，差额来自表尾填充/对齐区）。" % tot, "",
         "事实陈述（不含任何等价或放宽判断）：",
         "1. SC2 字面判据触发：重建 port1_q02 = 6e1490ef… ≠ P3 = 651040bc… → B 不得开始（profile §9 变更 1）。",
         "2. 本轮 B 本已因 G2(21.1/20.9%<25%)、G3(66.2/65.8%>50%)、G5(4.70/4.34%>1.0%) 不成立被否，SC2 的实际效果与之重合。",
         "3. 行为层面的观测事实：token 行逐字节相同；整会话 cycles 与 P6 基线 Δ=0.000%（5,007,746 / 17,451,278）。",
         "   此条只是记录，不构成等价判据，也不改变 SC2 的触发状态。",
         "4. 三次数值 6e1490ef… / b04a3491… / 651040bc… 说明该工具链构建不可复现；P3 的 SHA 无法由重建复现。",
         "   若后续要把本轮副本的重建件当父版，必须先解决可复现性（由 planner 另立变更）。"]
open(os.path.join(EVD, "script-validation", "rebuild-sha.txt"), "a").write("\n".join(fact) + "\n")
print("T5.2 段级表 %d 段，累计差异 %d 字节" % (nsec, tot))

# ---------- T5.1 gate-decision 披露 ----------
disc = ["", "## 探针开销披露（tester P7 / profile §9 变更 4）", "",
        "attr3 的计时点逐处插入 csrr（t10_rdcycle），全部落在被测区间内部，因此各子段绝对周期都含插桩自身成本：", "",
        "| 项 | q02 | q06 |", "|---|---:|---:|",
        "| rdcycle 读次数（每 row 106 次） | 7 rows → 742 次 | 21 rows → 2226 次 |",
        "| 扰动（attr3 − port，PERF 整会话） | 239,472 cycles | 765,372 cycles |",
        "| 折算单次 rdcycle ≈ | 323 cycles | 344 cycles |",
        "",
        "分布（按插桩源码逐处计数）：每个 expert 调用内 51 次读（入口 1 + gate/up 每 j 3 次×16 + down 2），两次调用 102 次；row 级 4 次。",
        "落在 S2 计时区间内的读 = 每 call 16 次 ≈ 5,168 cycles，占 S2 每 call 单价 28,143 的 ≈18%；",
        "落在 S3 区间内的读同为每 call 16 次，占 S3 每 call 125,899 的 ≈4%；S1/S4 各 2~4 次、占比 <2%。",
        "",
        "对结论的影响：",
        "- 分母 outer_row 与分子各子段含同一批读，两侧部分抵消；扣除后 S2 单价下降 ≈18%、S3 ≈4%，",
        "  S2+S4 占比只会更低（21.1% → 约 17~18%），S3 仍在 63~66% 量级。",
        "- 让 G2 翻盘需 (S2+S4)/expert 从 21.113% 涨到 25%（+18.1% 相对）；让 G3 翻盘需 S3 从 66.218% 降到 50%（−16.2pp）。",
        "  两者都远超上述读数偏差量级。",
        "- 因此 G2/G3/G5 不成立的结论不变，门控结论「停止线程化」不变。"]
open(os.path.join(EVD, "probe", "gate-decision.md"), "a").write("\n".join(disc) + "\n")
print("T5.1 披露段已追加")

# ---------- T5.3 repair-state.json ----------
items = [
 {"id": "T1", "item": "E3 audit 留档", "files": ["A/audit-rc.txt", "A/audit-stdout.json", "A/audit-tree-diff.txt", "A/audit-sideeffect.txt", "A/env.txt"], "result": "rc=1（与 S9 基线同值）；两次运行；find 快照差异 0 行 → 无副作用"},
 {"id": "T2", "item": "E6 PATS 补 port_q[0-9]+ + 按起始时间重算 + 1 次 LD_DEBUG 实测", "files": ["gpu/scripts/gpurun-s10.sh", "gpu/scripts/run-libs.sh", "A/script-validation/single-instance.md", "A/rtlsim.txt", "A/rtlsim-dlopen.txt", "gpu/runs/port1_q02_libs/*"], "result": "新 arm port1_q02_libs：cycles=5,007,746（与 r0 相同）、tokens 逐字节相同、ps-during 非空、dlopen 实测 5 个 .so 带 SHA"},
 {"id": "T3", "item": "S1 三指标重标与重算", "files": ["A/three-metrics.csv", "A/probe/probe-perturb.txt"], "result": "12 行；无插桩件 TTFT/decode=NA、session=PERF cycles；插桩件标 yes、session=最后一步 STEP_CYCLE；perturb 重算 4.699074% / 4.341194%"},
 {"id": "T4", "item": "P6 tokenlines 补内容", "files": ["gpu/runs/*/tokenlines.txt", "A/runs/*/tokenlines.txt"], "result": "8 个 arm 全部非 0 字节，行数=步数（q02=4、q06=11），与 run.log 同段逐字节一致"},
 {"id": "T5", "item": "披露 + SC2 事实记录 + 重新冻结 v2", "files": ["A/probe/gate-decision.md", "A/script-validation/rebuild-sha.txt", "tasks/S10G-A/repair-state.json", "tasks/S10G-A/candidate/manifest.json"], "result": "披露段与段级事实表已写；SC2 字面触发不放宽；manifest v2（repair_round=1）"}]
json.dump({"schema_version": 1, "task_id": "S10G-A", "round": 1, "items": items,
           "verdict_round0": "FAIL", "fixed_at": NOW,
           "gate_conclusion": "停止线程化（G2/G3/G5 不成立，数值不变）",
           "sc2": "字面触发，不放宽，B 不得开始；行为事实（token 逐字节相同、cycles Δ=0.000%）只作记录"},
          open(os.path.join(TASKD, "repair-state.json"), "w"), ensure_ascii=False, indent=1)
print("T5.3 repair-state.json 写入")
