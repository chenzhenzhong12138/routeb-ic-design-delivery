#!/bin/bash
set -u
H=~/t9/out/host
A="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A"
G="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题双端验收-20261108"
for q in 00 09; do
  echo "===== q$q parent vs candidate ====="
  python3 "$A/scripts/compare_transcripts.py" $H/parent-q$q.txt $H/candidate-q$q.txt
  echo "rc=$?"
  echo "===== q$q parent(host) vs sealed target golden ====="
  ls -l "$G/$q/cpu-console.log" 2>/dev/null || echo "no golden"
  if [ -f "$G/$q/cpu-console.log" ]; then
    python3 "$A/scripts/compare_transcripts.py" "$G/$q/cpu-console.log" $H/parent-q$q.txt | head -30
  fi
done
