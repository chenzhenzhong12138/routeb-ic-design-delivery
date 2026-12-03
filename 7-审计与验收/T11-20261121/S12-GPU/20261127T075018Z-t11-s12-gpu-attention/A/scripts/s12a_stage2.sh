#!/bin/bash
set -u
EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"; EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"
bash "$EVD/A/scripts/s12a_build_cand.sh"
bash "$EVD/A/scripts/s12a_run.sh" micro_s12a "$EXZ/bin/micro_s12a" -
cp "$EXZ/runs/micro_s12a/run.log" "$EVD/A/micro/run.log" 2>/dev/null || true
cp "$EXZ/runs/micro_s12a/launch.txt" "$EVD/A/micro/launch.txt" 2>/dev/null || true
cp "$EXZ/runs/micro_s12a/maps-window.txt" "$EVD/A/micro/maps-window.txt" 2>/dev/null || true
grep -a '^S12_MICRO_CMP\|^S12_MICRO_RDPROBE' "$EXZ/runs/micro_s12a/run.log" || echo "NO_CMP_LINE"
bash "$EVD/A/scripts/s12a_disasm.sh"
echo "STAGE2_DONE $(date -Is)"
