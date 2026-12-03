#!/bin/bash
# S11G-A 构建：逐字沿用 S9 gpubuild-s9b.sh 的 CUCC 参数，只换实验根与产物名
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
TOOLS="$ROOT/tools"
LIVE="$R/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu"
LIVERUN="$LIVE/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw/runtime"
OCLDIR="/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
EXZ="/mnt/d/RouteB-work/T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne"
W="$EXZ/work"; LOGS="$EXZ/logs"; BINDIR="$EXZ/bin"; SRCD="$EXZ/src"
mkdir -p "$W" "$LOGS" "$BINDIR" "$SRCD"
export HIP_CLANG_PATH="$ROOT/shim/llvm/bin"
export LD_LIBRARY_PATH="$TOOLS/llvm-vortex/lib:$OCLDIR"
export PATH="$ROOT/shim/llvm/bin:$PATH"
CUCC="$TOOLS/chipstar/bin/cucc -O2 -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs -std=c++17 -DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4 -DVX_CFG_FPU_TYPE=STD --offload-pointer-width=32 --hip-path=$TOOLS/chipstar -L$TOOLS/chipstar/lib -Wl,-rpath,$TOOLS/chipstar/lib -Wl,-rpath-link,$LIVERUN -Wl,-rpath-link,$TOOLS/pocl/lib -Wl,-rpath-link,$TOOLS/llvm-vortex/lib -O2 -I. native_nano_instr.cu -o native_nano_instr -L$OCLDIR -l:libOpenCL.so.1 -lpthread"
build() {
  local name="$1" src="$2"
  cp "$src" "$W/$name.cu"
  local cmd="${CUCC/ native_nano_instr.cu -o native_nano_instr/ $name.cu -o $name}"
  ( cd "$W" && timeout 900 bash -c "$cmd" > "$LOGS/build-$name.log" 2>&1 )
  local rc=$? sz=0 sh=""
  if [ -f "$W/$name" ]; then sz=$(stat -c %s "$W/$name"); sh=$(sha256sum "$W/$name" | cut -d" " -f1); cp "$W/$name" "$BINDIR/$name"; fi
  python3 -c "import json,sys; print(json.dumps({'name':sys.argv[1],'rc':int(sys.argv[2]),'bin_bytes':int(sys.argv[3]),'bin_sha256':sys.argv[4],'cucc_cmd':sys.argv[5]}))" "$name" "$rc" "$sz" "$sh" >> "$LOGS/build-summary.jsonl"
  echo "BUILD $name rc=$rc bytes=$sz sha=$sh"
}
rm -f "$LOGS/build-summary.jsonl"
echo "CUCC_CMD_VERBATIM: ${CUCC}"
build micro_s11a "$EXZ/micro/micro_s11a.cu"
build s11a_port1_q02 "$SRCD/port1_q02.cu"
build s11a_port1_q06 "$SRCD/port1_q06.cu"
echo BUILD_ALL_DONE $(date -Is)
