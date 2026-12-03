#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
export PATH="$HOME/t9/venv/bin:$PATH"
export PYTHON="$HOME/t9/venv/bin/python3"
export COURSE_VERILATOR_BIN=/usr/bin/verilator
export COURSE_LIBC_CACHE="$R/8-本轮实验/nano-baseline-1793253668984369265/soc/software/libc"
TAG="$1"; QID="$2"; SRC="$3"
cd ~/t9/tree
mkdir -p ~/t9/logs
timeout -s TERM 1800 ~/t9/venv/bin/python scripts/run_t9_target.py \
  --image-dir ~/t9/img/q$QID --candidate "$SRC" \
  --out ~/t9/out/A-$TAG --tag "$TAG" > ~/t9/logs/$TAG.launch 2>&1
echo "$TAG rc=$? $(date -Is)" >> ~/t9/logs/A-target-run.txt
