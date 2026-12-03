#!/bin/bash
set -u
mkdir -p ~/t9/vsrc/parent ~/t9/vsrc/candidate
cp ~/t9/src/parent.c ~/t9/vsrc/parent/student_mini_native_nano.c
cp ~/t9/src/candidate.c ~/t9/vsrc/candidate/student_mini_native_nano.c
sha256sum ~/t9/vsrc/*/student_mini_native_nano.c
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
A="$R/7-审计与验收/T9-20261120/A"
rm -rf ~/t9/out/B-parent-q00 ~/t9/out/B-cand-q00
bash "$A/scripts/run-target.sh" B-parent-q00 00 /home/czz/t9/vsrc/parent/student_mini_native_nano.c
bash "$A/scripts/run-target.sh" B-cand-q00 00 /home/czz/t9/vsrc/candidate/student_mini_native_nano.c
echo "chain-B done $(date -Is)" >> ~/t9/logs/A-target-run.txt
