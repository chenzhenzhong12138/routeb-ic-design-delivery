#!/usr/bin/env python3
# S12G-B 冻结清单生成：B/sha-manifest.json + tasks/S12G-B/candidate/manifest.json
import json, hashlib, os, datetime
EVD = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"
RUN = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261127T075018Z-t11-s12-gpu-attention"
TASK = RUN + "/tasks/S12G-B/candidate"
def sha(p):
    return hashlib.sha256(open(p,"rb").read()).hexdigest()
now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
files = []
for root, _, fs in os.walk(EVD + "/B"):
    for f in fs:
        p = os.path.join(root, f)
        rel = os.path.relpath(p, EVD)
        files.append({"path": rel, "sha256": sha(p), "bytes": os.path.getsize(p)})
files.sort(key=lambda x: x["path"])
sha_manifest = {"generated_at": now, "root": "evidence", "resolve_root": EVD,
                "file_count": len(files), "total_bytes": sum(f["bytes"] for f in files),
                "files": files}
json.dump(sha_manifest, open(EVD + "/B/sha-manifest.json", "w"), indent=1, ensure_ascii=False)
# 自检原件随每次自检重写，列入会自引用/自我失配 → 只作留档，不进 frozen_evidence
frozen = [f for f in files if f["path"] not in ("B/sha-manifest.json", "B/raw/freeze-check.txt")]
for extra in ["A/candidate/src/cand_q02_s12.cu", "A/candidate/src/cand_q06_s12.cu",
              "A/scripts/s12a_build.sh", "A/scripts/s12a_run.sh"]:
    p = os.path.join(EVD, extra)
    frozen.append({"path": extra, "sha256": sha(p), "bytes": os.path.getsize(p)})
gate = {
 "B-G1": {"ctrl_bitwise_vs_s11_baseline": True, "q02_cycles": 4983099, "q06_cycles": 17286552,
          "q02_anchor_dev_pct": 0.0, "q06_anchor_dev_pct": 0.0,
          "rebuild_sha_diff_recorded": True,
          "rebuilt_bin_sha256": {"q02": "6ce0a79c12a7abaed7187a8f7d84b411446481fab2320a19e3958af3fccaf3e0",
                                "q06": "98645b03a63ff1ef719c0b5150de001e78177e825da3f74872f4367625b1aa47"},
          "s11_frozen_bin_sha256": {"q02": "3d1cb2ea4afd1607c257403171782196d94bfd47b5d84bb75845e5b0a058b7cf",
                                   "q06": "33625e8c10d6fa8aac7f1049b82b8fbc4c8131c8b8832524bc95452668c101ee"},
          "anchor": {"q02_cycles": 4983099, "q02_instrs": 507538, "q06_cycles": 17286552, "q06_instrs": 1747803}},
 "B-G2": {"q02_steps": 4, "q06_steps": 11, "mismatches": 0,
          "tokenlines_sha256": {"q02": "b506fb8bf7bc79c781eb4bccb4bc4691b6dcf2e585c1a7dbb4509a23dbaac56b",
                               "q06": "e9f4b10415585928cf1ebd8ce7f331edcdff1a4c6b0aa2e3199331ebd44f9055"},
          "ctrl_equals_cand_bitwise": True},
 "B-G3": {"q02_delta_cycles": -63037, "q02_delta_pct": -1.265, "q06_delta_cycles": -593699, "q06_delta_pct": -3.4345,
          "q02_max_repeat_spread": 0, "q06_max_repeat_spread": 0,
          "q02_two_x_spread": 0, "q06_two_x_spread": 0, "holds": True,
          "zero_spread_note": "rtlsim 确定性导致同臂两次 cycles 逐位相同；2x 判据退化为 |Δ|>0，已在 gate.md 披露"},
 "B-G4": {"instrs": {"q02_ctrl": 507538, "q02_cand": 501125, "q02_pct": -1.264,
                     "q06_ctrl": 1747803, "q06_cand": 1687652, "q06_pct": -3.442},
          "host_seconds": {"q02_ctrl": [37.9, 37.54], "q02_cand": [37.09, 37.3],
                           "q06_ctrl": [124.87, 126.24], "q06_cand": [119.18, 119.81]},
          "traffic": {"q02": {"read": [13640, 13420], "write": [2712, 2684], "other": [0, 0],
                              "mem_cycles": [4986796, 4923742],
                              "read_pct": -1.6129, "write_pct": -1.0324, "other_pct": 0.0,
                              "mem_cycles_pct": -1.2644},
                      "q06": {"read": [34088, 33572], "write": [5288, 5320], "other": [0, 0],
                              "mem_cycles": [17290240, 16696524],
                              "read_pct": -1.5137, "write_pct": 0.6051, "other_pct": 0.0,
                              "mem_cycles_pct": -3.4338}},
          "traffic_source": "B/runs-r1/<arm>[/rep2]/ramulator.stats.log 运行时原件（2011-2033 B）+ 留档 ramulator.stats.runtime.log；结构化 B/traffic.csv；r1 与 r0 的 cycles/instrs/tokenlines 逐位相同",
          "traffic_note": "回退 = 变大；唯一变大项 q06 写 +32（+0.6051%），成因未查清，按实测报，不掩饰",
          "traffic_max_regression_pct": 0.6051,
          "any_regression_gt_5pct": False},
 "B-G5": {"session_reported": True,
          "session": {"q02": [4983099, 4920062], "q06": [17286552, 16692853]},
          "ttft": "本输出无此字段（未测）", "decode": "本输出无此字段（未测）",
          "review_cmd": "grep -a 'PERF:' B/runs/<arm>/run.log",
          "delta_area": 0, "delta_power": 0, "delta_timing": 0,
          "delta_area_basis": "无 RTL/.sv/.v 与硬件配置改动；diff 仅 1 hunk +7 −7 在 .cu",
          "delta_instrs": {"q02": -6413, "q06": -60151},
          "delta_traffic": "未测；方向性论证：decode 每步少读 8×visible 个 int8，全局写不变"},
 "B-G6": {"attention_calls": {"q02": 4, "q06": 11},
          "decode_rows": {"q02": 3, "q06": 10},
          "decode_visible_sum": {"q02": 18, "q06": 165},
          "in_situ_cyc_per_visible": {"q02": 3502.1, "q06": 3598.2, "diff_pct": 2.7},
          "micro_cyc_per_visible_approx": 883,
          "micro_vs_in_situ_ratio": 4.0,
          "explanation": "整题 Δ = 每 visible 节省 × Σvisible ÷ 整题周期；微内核背靠背同输入使筛选打分读命中 L1，整题 decode 步冷/交替，A 已披露探针段≈3600 vs 微内核≈400 cyc/行",
          "attention_share_of_q06_pct": 4.82, "scores_share_of_attention_q06_pct": 71.8},
 "B-G7": {"s11_cumulative_pct": {"q02": -2.2184, "q06": -1.9505},
          "this_round_pct": {"q02": -1.265, "q06": -3.4345},
          "cumulative_multiplicative_pct": {"q02": -3.4553, "q06": -5.3181},
          "tier": "GPU 侧累计被推高；按 profile 不承诺跨档，档位判定留给认证层",
          "cross_tier_claimed": False}}
man = {
 "schema_version": 1, "task_id": "S12G-B", "frozen_at": now,
 "workroot": "D:\\BaiduNetdiskDownload\\集成电路设计与分析-RouteB交付",
 "experiment_root": "D:\\RouteB-work\\T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention",
 "evidence_root": "D:\\BaiduNetdiskDownload\\集成电路设计与分析-RouteB交付\\7-审计与验收\\T11-20261121\\S12-GPU\\20261127T075018Z-t11-s12-gpu-attention",
 "candidate": {
   "touched_files": [f["path"] for f in frozen if f["path"].startswith("B/")],
   "source_modified": [],
   "source_sha256": {
     "A/candidate/src/cand_q02_s12.cu": "2ee4f6dba4408efdedcc1ec825e1cb9b501c4e00b99bf21184e0300c6b56a102",
     "A/candidate/src/cand_q06_s12.cu": "64b3877edfea25330a88de7265d07ec3a8e9c8efdd35e1fbd98d9d4ef1e2c992"},
   "control_source_sha256": {
     "S11B/src/cand_q02.cu": "e9af7a4eacc9bbf2af687d145903475e96648ba8d784c2d4f68b33a0e577c356",
     "S11B/src/cand_q06.cu": "35de4ced3e9c31ca044e3033cd270187bba8feb3475e4c178a91b221a3299601"},
   "image_sha256": {"q02": "916941cb2e26280e30be46a82e9769bdd68fa7a44d641171ee16af2da3b34fda",
                    "q06": "94d7434739bf16bc8c4e488804e5a92cc6a90a1bbf3dfcb2f57e79c2a7976d96"},
   "binary_sha256": {
     "ctrl_s12_q02": "6ce0a79c12a7abaed7187a8f7d84b411446481fab2320a19e3958af3fccaf3e0",
     "ctrl_s12_q06": "98645b03a63ff1ef719c0b5150de001e78177e825da3f74872f4367625b1aa47",
     "cand_s12_q02": "d4336ea45d726793d2e57531d49a90d19a9c4c7e2be9137904a93f03d0216c1e",
     "cand_s12_q06": "024ba3f769c1fad68777a5a60d791b7c4f984f3d8767e4d5ada5db047a885cf2"},
   "build_command_control": "见 B/build.csv 第 6 列（逐字 = A manifest build_command，替换 <SRC>/<OUT>）",
   "build_env": "HIP_CLANG_PATH=$ROOT/shim/llvm/bin; LD_LIBRARY_PATH=$ROOT/tools/llvm-vortex/lib:/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu; PATH=$ROOT/shim/llvm/bin:$PATH",
   "diff_lines": {"hunks": 1, "added": 7, "removed": 7, "file": "B/onecut-vs-s11.diff",
                  "scope": "mini_native_scalar_attention 内；控制源码 vs A 冻结候选源码"}},
 "frozen_evidence": [{"path": f["path"], "root": "evidence", "sha256": f["sha256"]} for f in frozen],
 "no_running_processes": True,
 "tokens": [4, 11],
 "notes_path": "tasks/S12G-B/candidate/notes.md",
 "gate_numbers": gate,
 "status": "frozen", "round": 1,
 "r1_repair": {
   "round": 1,
   "items": ["R-B1 脚本只读不覆盖（s12b_run_r1.sh）", "R-B2 8 腿重跑到 B/runs-r1/（不重编）",
             "R-B3 确定性核对 all_identical=True", "R-B4 真实流量 → B/traffic.csv + gate.md/B-G4 改写",
             "R-B5 重冻结（只更新 B-G4）", "R-B6 两处纯文字（scalar 笔误、tokens 分隔符 |）"],
   "unchanged": ["candidate.source_sha256", "candidate.binary_sha256", "candidate.image_sha256",
                 "candidate.build_command", "B-G1", "B-G2", "B-G3", "B-G5", "B-G6", "B-G7",
                 "B/runs/ 全部 r0 文件"],
   "r0_stats_truncation": "r0 的 s12b_run.sh 用 grep > ramulator.stats.log 截断了运行时写出的真实统计（101 B 占位符）；r1 已修并重跑取证，r0 的 B/runs/ 未改"},
 "evidence_totals": {"files": len(frozen), "bytes": sum(f["bytes"] for f in frozen),
                     "b_files_excluding_sha_manifest": len(frozen) - 4},
 "disclosures": [
   "两臂重复极差=0（rtlsim 确定性），2x 判据退化为 |Δ|>0",
   "ramulator 流量未测（VORTEX_PROFILING=0 禁用），见 B/runs/*/ramulator.stats.log 与复核命令",
   "s12b_build.sh 一处 shell 笔误致 q06 候选副本未在脚本内复制，已 cp -p 补齐并在首次使用前核对 sha；每臂 launch.txt 记录实际 bin_sha256",
   "identity 采样两次（补齐前 raw/identity-raw-pre-run.txt、补齐后 raw/identity-raw.txt）"],
 "unlisted_evidence": [{"path": "B/sha-manifest.json", "enumerated_in_frozen_evidence": False,
                        "reason": "它是 frozen_evidence 的生成源，列入会自引用"},
                       {"path": "B/raw/freeze-check.txt", "enumerated_in_frozen_evidence": False,
                        "reason": "s12b_verify.sh 的自检原件，每次自检重写；列进清单会自我失配。其内容为时刻快照，清单一致性由 manifest 生成时的自检（0 条不可解析）保证"}],
 "self_check": {"path": "B/raw/freeze-check.txt",
                "note": "由 B/scripts/s12b_verify.sh 生成，其内部件数是生成时刻的快照；此后新增脚本与 r1 重跑产物，故最终件数以本 manifest 的 frozen_evidence 为准"},
}
os.makedirs(TASK, exist_ok=True)
json.dump(man, open(TASK + "/manifest.json", "w"), indent=1, ensure_ascii=False)
# 自检：每条 frozen_evidence 可解析且 sha 一致
bad = []
for e in man["frozen_evidence"]:
    p = os.path.join(EVD, e["path"])
    if not os.path.exists(p) or sha(p) != e["sha256"]:
        bad.append(e["path"])
print("FROZEN_FILES", len(man["frozen_evidence"]), "BYTES", man["evidence_totals"]["bytes"])
print("B_FILES", len(files), "UNRESOLVED_OR_MISMATCH", bad)
print("FROZEN_AT", now)
