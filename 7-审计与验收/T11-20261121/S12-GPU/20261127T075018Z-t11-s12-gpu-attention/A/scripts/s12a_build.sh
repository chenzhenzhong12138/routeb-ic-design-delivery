#!/bin/bash
# S12G-A 构建：cucc 命令逐字取 S11 B/build.csv 第 8 列，只换源码名/输出名
# 用法: s12a_build.sh <srcdir> <src.cu> <outbin>
set -u
ROOT=/home/czz/t11s9gpu-20261125T195013Z
# HIP_CLANG_PATH 是 S11 B/scripts/s11b_build.sh L18 的必需环境（否则 cucc 去找构建机硬编码路径）
export HIP_CLANG_PATH="$ROOT/shim/llvm/bin"
export LD_LIBRARY_PATH="$ROOT/tools/llvm-vortex/lib:/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
export PATH="$ROOT/shim/llvm/bin:$PATH"
D="$1"; SRC="$2"; OUT="$3"
cd "$D" || exit 3
CUCC='/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/bin/cucc -O2 -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs -std=c++17 -DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4 -DVX_CFG_FPU_TYPE=STD --offload-pointer-width=32 --hip-path=/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar -L/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/lib -Wl,-rpath,/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/lib -Wl,-rpath-link,/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw/runtime -Wl,-rpath-link,/home/czz/t11s9gpu-20261125T195013Z/tools/pocl/lib -Wl,-rpath-link,/home/czz/t11s9gpu-20261125T195013Z/tools/llvm-vortex/lib -O2 -I.'
echo "=== build start $(date -Is) cwd=$D src=$SRC out=$OUT"
eval "$CUCC \"$SRC\" -o \"$OUT\" -L/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu -l:libOpenCL.so.1 -lpthread" 2>&1 | tail -20
rc=${PIPESTATUS[0]}
echo "BUILD_RC=$rc"
[ -f "$OUT" ] && { echo "OUT_SHA=$(sha256sum "$OUT" | cut -d' ' -f1)"; echo "OUT_BYTES=$(stat -c %s "$OUT")"; }
echo "=== build end $(date -Is)"
exit $rc
