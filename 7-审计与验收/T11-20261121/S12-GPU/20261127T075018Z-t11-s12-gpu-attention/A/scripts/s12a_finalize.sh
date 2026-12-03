#!/bin/bash
set -u
EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"; EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"
cp "$EXZ/runs/probe_q02/launch.txt" "$EVD/A/probe/launch-q02.txt"
cp "$EXZ/runs/probe_q06/launch.txt" "$EVD/A/probe/launch-q06.txt"
cp "$EXZ/runs/probe_q02/run.log" "$EVD/A/probe/run-q02.log"
cp "$EXZ/runs/probe_q06/run.log" "$EVD/A/probe/run-q06.log"
{ echo "=== FINAL_PS $(date -Is) ==="
  ps -eo pid,etimes,args | grep -Ei 'rtlsim|vortex|native_nano|Vsim|port1_q[0-9]|cucc|micro_s12|probe_s12|cand_q[0-9]|ctrl_q[0-9]|s12a_|s12b_' | grep -v grep || echo "NONE (no matching process)"; } > "$EVD/A/final-ps.txt"
cat "$EVD/A/final-ps.txt"
ls -l "$EVD/A/probe/" | tail -n +2
