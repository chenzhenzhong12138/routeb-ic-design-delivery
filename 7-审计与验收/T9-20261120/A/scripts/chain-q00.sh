#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
A="$R/7-审计与验收/T9-20261120/A"
export COURSE_VERILATOR_BIN=/usr/bin/verilator
export COURSE_LIBC_CACHE="$R/8-本轮实验/nano-baseline-1793253668984369265/soc/software/libc"
rm -rf ~/t9/out/A-parent-q00 ~/t9/out/A-cand-q00
bash "$A/scripts/run-target.sh" parent-q00 00 /home/czz/t9/src/parent.c
echo "--- parent-q00 done $(date -Is) ---"
bash "$A/scripts/run-target.sh" cand-q00 00 /home/czz/t9/src/candidate.c
echo "--- cand-q00 done $(date -Is) ---"
