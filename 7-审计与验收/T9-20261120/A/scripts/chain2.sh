#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
A="$R/7-审计与验收/T9-20261120/A"
cp "$A/scripts/run_t9_target.py" ~/t9/tree/scripts/run_t9_target.py
O=~/t9/out/A-parent-q00
# 1. parent sim (already built) with modules cwd
cd $O/work/soc/gateware
timeout -s TERM 600 ./obj_dir/Vsim > $O/console.log 2>&1
echo "parent-sim rc=$? $(date -Is)" >> ~/t9/logs/A-target-run.txt
grep -c STUDENT_NATIVE_TOKEN $O/console.log || true
# 2. candidate: build + run
bash "$A/scripts/run-target.sh" cand-q00 00 /home/czz/t9/src/candidate.c
echo "cand done $(date -Is)" >> ~/t9/logs/A-target-run.txt
