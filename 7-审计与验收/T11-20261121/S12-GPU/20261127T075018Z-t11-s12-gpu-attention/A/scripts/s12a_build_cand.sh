#!/bin/bash
# S12G-A 构建：两个候选 + 小内核（命令逐字取 S11 B/build.csv，只换源码名/输出名）
set -u
EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"; EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"
B="$EVD/A/scripts/s12a_build.sh"
bash "$B" "$EXZ/src/cand" cand_q02_s12.cu "$EXZ/bin/cand_q02_s12" > "$EVD/A/candidate/build-q02.log" 2>&1; echo "CAND_Q02_RC=$?"
bash "$B" "$EXZ/src/cand" cand_q06_s12.cu "$EXZ/bin/cand_q06_s12" > "$EVD/A/candidate/build-q06.log" 2>&1; echo "CAND_Q06_RC=$?"
bash "$B" "$EXZ/src/micro" micro_s12a.cu "$EXZ/bin/micro_s12a" > "$EVD/A/micro/build.log" 2>&1; echo "MICRO_RC=$?"
grep -h 'OUT_SHA\|OUT_BYTES\|BUILD_RC' "$EVD/A/candidate/build-q02.log" "$EVD/A/candidate/build-q06.log" "$EVD/A/micro/build.log"
echo "BUILD_ALL_DONE $(date -Is)"
