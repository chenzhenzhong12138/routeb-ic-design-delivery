#!/bin/bash
# S12G-B 冻结自检：只读件未改 + 清单可解析 + 无并发进程 + 目录盘点
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
E="$R/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"
RUN="$R/7-审计与验收/relay-runs/20261127T075018Z-t11-s12-gpu-attention"
{
echo "=== 冻结自检 $(date -Is) ==="
echo "--- A 候选源 / A manifest（应保持 A 冻结 sha）---"
sha256sum "$E/A/candidate/src/cand_q02_s12.cu" "$E/A/candidate/src/cand_q06_s12.cu" "$RUN/tasks/S12G-A/candidate/manifest.json"
echo "--- S11 只读源（应 e9af7a4e / 35de4ced）---"
sha256sum "$R/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne/B/src/cand_q02.cu" "$R/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne/B/src/cand_q06.cu"
echo "--- 证据根结构 ---"; ls "$E"; echo "[B/]"; ls "$E/B"
echo "--- 任务侧 ---"; ls "$RUN/tasks/S12G-B/candidate"
echo "--- 并发进程 ---"; ps -eo pid,args | grep -Ei "rtlsim|vortex|native_nano|Vsim|cucc|ctrl_s12|cand_s12" | grep -v grep || echo NONE
echo "--- manifest 自检 ---"
python3 - "$RUN/tasks/S12G-B/candidate/manifest.json" "$E" <<'PYEOF'
import json,hashlib,os,sys
m=json.load(open(sys.argv[1])); E=sys.argv[2]
bad=[e["path"] for e in m["frozen_evidence"]
     if not os.path.exists(os.path.join(E,e["path"]))
     or hashlib.sha256(open(os.path.join(E,e["path"]),"rb").read()).hexdigest()!=e["sha256"]]
print("task_id=%s status=%s round=%s frozen=%d unresolved=%d" % (m["task_id"],m["status"],m["round"],len(m["frozen_evidence"]),len(bad)))
print("gates=%s" % sorted(m["gate_numbers"].keys()))
print("bad=%s" % bad)
PYEOF
echo "--- 体积 ---"; du -sb "$E/B" | cut -f1
} > "$E/B/raw/freeze-check.txt" 2>&1
cat "$E/B/raw/freeze-check.txt"
