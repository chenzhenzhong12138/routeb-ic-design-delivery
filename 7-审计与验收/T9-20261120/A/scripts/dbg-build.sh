#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
export COURSE_VERILATOR_BIN=/usr/bin/verilator
export COURSE_LIBC_CACHE="$R/8-本轮实验/nano-baseline-1793253668984369265/soc/software/libc"
cd ~/t9/tree
echo "=== build.log bytes: $(wc -c < ~/t9/out/A-parent-q00/work/build.log) ==="
cat ~/t9/out/A-parent-q00/work/build.log
echo "=== manual build child ==="
rm -rf ~/t9/out/dbg && mkdir -p ~/t9/out/dbg/work
cp -r ~/t9/out/A-parent-q00/work/candidate-bios ~/t9/out/dbg/work/ 2>/dev/null
cp ~/t9/out/A-parent-q00/work/loader.bin ~/t9/out/dbg/work/ 2>/dev/null
~/t9/venv/bin/python scripts/run_t9_target.py --image-dir ~/t9/img/q00 --candidate ~/t9/src/parent.c --out ~/t9/out/dbg --tag dbg --build-only 2>&1 | tail -25
echo "dbg rc=$?"
