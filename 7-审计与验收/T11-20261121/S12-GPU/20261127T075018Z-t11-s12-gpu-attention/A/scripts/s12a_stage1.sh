#!/bin/bash
# S12G-A 阶段一：构建两个探针并串行跑 q02/q06（只用于定位，不做收益判定）
set -u
EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"; EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"; S="$EXZ/src/probe"
bash "$EVD/A/scripts/s12a_build.sh" "$S" probe_s12a_q02.cu "$EXZ/bin/probe_s12a_q02" || exit 4
bash "$EVD/A/scripts/s12a_build.sh" "$S" probe_s12a_q06.cu "$EXZ/bin/probe_s12a_q06" || exit 5
bash "$EVD/A/scripts/s12a_run.sh" probe_q02 "$EXZ/bin/probe_s12a_q02" /home/czz/t10/img/q02/image.bin
bash "$EVD/A/scripts/s12a_run.sh" probe_q06 "$EXZ/bin/probe_s12a_q06" /home/czz/t10/img/q06/image.bin
echo "STAGE1_DONE $(date -Is)"
