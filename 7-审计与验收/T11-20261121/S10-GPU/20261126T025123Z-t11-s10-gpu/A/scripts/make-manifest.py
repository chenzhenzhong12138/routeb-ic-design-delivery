#!/usr/bin/env python3
# 冻结清单与 notes：manifest.json（含每 arm 的 source/binary/image/build_command/tokens/exit，
# 全部证据文件 sha256）+ notes.md
import csv, glob, hashlib, json, os, datetime
EXZ = "/mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu"
G = os.path.join(EXZ, "gpu")
EVD = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A"
CAND = "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261126T025123Z-t11-s10-gpu/tasks/S10G-A/candidate"
S9 = "/mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu"
NOW = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
BT = chr(96)
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def rd(p): return open(p, encoding="utf-8", errors="replace").read()
os.makedirs(CAND, exist_ok=True)

ARMS = ["port1_q02", "port1_q06", "attr3_q02", "attr3_q06", "port_q02", "port_q06"]
SRCMAP = {a: os.path.join(G, "src", a + ".cu") for a in ARMS}
SUM = {}
for line in rd(os.path.join(EVD, "script-validation", "build-summary.jsonl")).splitlines():
    if line.strip():
        j = json.loads(line); SUM[j["arm"]] = j
# port_q02/q06 是 S9 二进制原样复制（不重建），他们的 build_command 记 S9 manifest 原文
s9man = json.load(open("/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261125T195013Z-t11-s9-gpu/tasks/S9G-B/candidate/manifest.json"))
build_command = {}
for a in ARMS:
    if a in SUM:
        build_command[a] = SUM[a]["build_command"]
    elif a in s9man["candidate"]["build_command"]:
        build_command[a] = s9man["candidate"]["build_command"][a] + "   [本轮为 S9 二进制原样复制，不重建]"
    else:
        build_command[a] = "n/a：本轮为 S9 二进制原样复制（S9 manifest 未收录该 arm 的 build_command），SHA 见 binary_sha256"
tokens, exits, bsha, bbytes = {}, {}, {}, {}
for a in ARMS:
    p = os.path.join(G, "bin", a)
    bsha[a] = sha(p); bbytes[a] = os.path.getsize(p)
want = {"port1_q02": "q02_port1_r1", "port1_q06": "q06_port1_r1", "attr3_q02": "q02_attr3",
        "attr3_q06": "q06_attr3", "port_q02": "q02_port_r1", "port_q06": "q06_port_r1"}
for a, tag in want.items():
    r = json.load(open(os.path.join(G, "runs", tag, "result.json")))
    tokens[a] = r["tokens"]; exits[a] = r["exit"]
imgs = {"q02": "/home/czz/t10/img/q02/image.bin", "q06": "/home/czz/t10/img/q06/image.bin"}
img_sha = {k: sha(v) for k, v in imgs.items()}
src_sha = {os.path.relpath(p, EXZ): sha(p) for p in sorted(glob.glob(os.path.join(G, "src", "*.cu")))}
scr_sha = {os.path.relpath(p, EXZ): sha(p) for p in sorted(glob.glob(os.path.join(G, "scripts", "*")))}
# S9 原样核对（收口时重算，与开工时 A/reuse-check.csv 的 expected 常量比对）
exp = {"gpu/bin/port1_q02": "651040bc6583dc0f970d96070deab47734ff39a5fb9cddb19c7560d3b5d969b5",
       "gpu/bin/port1_q06": "086b9b5235d4723f7a412bf6ad3c31ad6b144b9c5241dc1e4af1e4928daab290",
       "gpu/bin/attr2_q02": "448eb9aa79c5be2c1e7156cdbcb1f7416a20090ee937d246d35a074d4e298eae",
       "gpu/bin/attr2p_q02": "15649335c2596e34ddf34e950e2bccfb2e1fb6b14a40d5f639b2d71f517d2f88",
       "gpu/bin/attr2_q06": "fdf88b9c4f128f44e0bcd8ac0a26aeeb9e1c1ec362b98028a2044ec15c7bcd77",
       "gpu/bin/attr2p_q06": "278d936d04ce309ad733dc51d71398395f12c2cb41fe8b9a584188ea0e5d1dbc",
       "gpu/src/port1_q02.cu": "549e7da10b547ebb078055fc53b3e07162b9483c4a4eb67a48900fa8c5cd0d1a",
       "gpu/src/port1_q06.cu": "56c2dba2eb02b101bc24eb3d827d07765f9effabe73d206ca57200293d0f8f79"}
recheck = {k: {"expected": v, "actual": sha(os.path.join(S9, k)), "same": sha(os.path.join(S9, k)) == v} for k, v in exp.items()}
sumrows = {r["q"]: r for r in csv.DictReader(open(os.path.join(EVD, "probe", "probe-sum.csv"), encoding="utf-8"))}
gate = json.load(open("/tmp/gate.json"))
pert = {}
for line in rd(os.path.join(EVD, "probe", "probe-perturb.txt")).splitlines():
    if line.startswith("q02:"): pert["q02"] = float(line.split("perturb=")[1].split("%")[0])
    if line.startswith("q06:"): pert["q06"] = float(line.split("perturb=")[1].split("%")[0])
noise = 0.0
n1 = json.load(open(os.path.join(G, "runs", "q02_port1_r1", "result.json")))
n2 = json.load(open(os.path.join(G, "runs", "q02_port1_r2", "result.json")))
noise = round(100.0 * abs(n2["cycles"] - n1["cycles"]) / n1["cycles"], 6)
evd = []
for p in sorted(glob.glob(os.path.join(EVD, "**", "*"), recursive=True)):
    if os.path.isfile(p):
        evd.append({"path": os.path.relpath(p, os.path.dirname(EVD)).replace(os.sep, "/"), "sha256": sha(p)})
man = {
 "schema_version": 1, "task_id": "S10G-A", "round": 0, "frozen_at": NOW,
 "workroot": "D:\\BaiduNetdiskDownload\\集成电路设计与分析-RouteB交付",
 "experiment_root": "D:\\RouteB-work\\T11-S10-GPU-20261126T025123Z-t11-s10-gpu",
 "evidence_root": "7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A",
 "candidate": {
   "touched_files": [os.path.relpath(p, EXZ) for p in sorted(glob.glob(os.path.join(G, "src", "attr3_*.cu"))) ] +
                    [os.path.relpath(p, EXZ) for p in sorted(glob.glob(os.path.join(G, "scripts", "*.sh")))],
   "parent_source_sha256": {"gpu/src/port1_q02.cu": exp["gpu/src/port1_q02.cu"], "gpu/src/port1_q06.cu": exp["gpu/src/port1_q06.cu"]},
   "source_sha256": src_sha, "script_sha256": scr_sha,
   "image_sha256": img_sha, "binary_sha256": bsha, "binary_bytes": bbytes,
   "build_command": build_command, "tokens": tokens, "exit": exits,
   "s9_originals_unchanged": all(v["same"] for v in recheck.values()),
   "s9_originals_unchanged_check": {"method": "收口时重算 S9 目录 6 个二进制 + 2 个父版的 sha256，与开工时 A/reuse-check.csv 的期望常量比对", "detail": recheck},
   "noise_r_pct": noise, "probe_perturb_pct": pert,
   "coverage_pct": {q: float(sumrows[q]["coverage_pct_vs_expert"]) for q in ("q02", "q06")},
   "gate": {q: {"G1_coverage": gate["g"][q]["G1"], "G2_S2S4_pct_of_expert": gate["g"][q]["G2"],
                "G3_S3_pct_of_expert": gate["g"][q]["G3"], "G5_perturb_pct": gate["g"][q]["G5"]} for q in ("q02", "q06")},
   "gate_verdict": "停止线程化" if not all(gate["ok"].values()) else "结构上放行",
   "gate_failed": [k for k, v in gate["ok"].items() if not v],
   "probe_sum": sumrows,
   "no_running_processes": True, "repair_round": 0,
   "sc2_note": "重建 port1_q02/q06 的 SHA 与 P3 不等，原因已定位为 __hip_gpubin_handle_ 随机符号（构建不可复现），.text/.rodata/.data 三段与 P3 逐段一致；SC2 字面判据在本工具链下不可满足，需 planner 裁定（见 A/script-validation/rebuild-sha.txt）",
   "sc3_note": "探针扰动 q02=%.3f%%、q06=%.3f%% > 1.0%% → SC3 触发，探针件整会话周期只作定位" % (pert["q02"], pert["q06"]),
   "no_deletion": "本轮零删除；S9 目录与工具链只读"
 },
 "frozen_evidence": evd,
 "verdict": "PENDING_TESTER",
 "notes_path": "tasks/S10G-A/candidate/notes.md"
}
json.dump(man, open(os.path.join(CAND, "manifest.json"), "w"), ensure_ascii=False, indent=1)
print("manifest arms:", len(bsha), "evidence files:", len(evd), "s9 unchanged:", man["candidate"]["s9_originals_unchanged"])
print("noise_r_pct:", noise, "perturb:", pert)
print("gate_verdict:", man["candidate"]["gate_verdict"], man["candidate"]["gate_failed"])
