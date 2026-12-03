#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
export COURSE_VERILATOR_BIN=/usr/bin/verilator
export COURSE_LIBC_CACHE="$R/8-本轮实验/nano-baseline-1793253668984369265/soc/software/libc"
cd ~/t9/tree
mkdir -p ~/t9/logs
timeout -s TERM 1800 ~/t9/venv/bin/python scripts/run_t9_target.py \
  --image-dir ~/t9/img/q00 --candidate ~/t9/src/parent.c \
  --out ~/t9/out/A-parent-q00 --tag parent-q00 > ~/t9/logs/parent-q00.launch 2>&1
echo "parent-q00 rc=$?" >> ~/t9/logs/A-target-run.txt
date -Is >> ~/t9/logs/A-target-run.txt
