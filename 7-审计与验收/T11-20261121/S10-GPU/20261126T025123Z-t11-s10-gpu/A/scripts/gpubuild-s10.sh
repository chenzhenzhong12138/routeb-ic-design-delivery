#!/bin/bash
# S10G-A 构建脚本：S9b 的副本，三处修正（详见 candidate/notes.md）：
#   1) 内联 Python 的 sys.argv 下标：原脚本只传 4 个实参却读 sys.argv[5] → IndexError → 摘要 0 字节；
#      这里补传第 5 个实参 build_command，下标语义与 S9 原意一致。
#   2) 摘要落点移到本轮证据根 A/script-validation/build-summary.jsonl，字段 arm/rc/bytes/sha256/build_command。
#   3) 构建命令逐字取自 S9 manifest（工具链与 include 路径不变），只换工作目录与输出名。
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
TOOLS="$ROOT/tools"
LIVE="$R/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu"
LIVERUN="$LIVE/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw/runtime"
OCLDIR="/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
EXZ="/mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu"
EVD="$R/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A"
W="$EXZ/work"; LOGS="$EXZ/logs"; BINDIR="$EXZ/bin"; SRCD="$EXZ/src"
SUM="$EVD/script-validation/build-summary.jsonl"
mkdir -p "$W" "$LOGS" "$BINDIR" "$SRCD" "$EVD/script-validation"
export HIP_CLANG_PATH="$ROOT/shim/llvm/bin"
export LD_LIBRARY_PATH="$TOOLS/llvm-vortex/lib:$OCLDIR"
export PATH="$ROOT/shim/llvm/bin:$PATH"
CUCC="$TOOLS/chipstar/bin/cucc -O2 -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs -std=c++17 -DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4 -DVX_CFG_FPU_TYPE=STD --offload-pointer-width=32 --hip-path=$TOOLS/chipstar -L$TOOLS/chipstar/lib -Wl,-rpath,$TOOLS/chipstar/lib -Wl,-rpath-link,$LIVERUN -Wl,-rpath-link,$TOOLS/pocl/lib -Wl,-rpath-link,$TOOLS/llvm-vortex/lib -O2 -I. native_nano_instr.cu -o native_nano_instr -L$OCLDIR -l:libOpenCL.so.1 -lpthread"
[ $? -eq 0 ] ; if [ $# -eq 0 ]; then : > "$SUM"; fi
build() {
  local name="$1" src="$2"
  cp "$src" "$W/$name.cu"
  local cmd="${CUCC/ native_nano_instr.cu -o native_nano_instr/ $name.cu -o $name}"
  ( cd "$W" && timeout 900 bash -c "$cmd" > "$LOGS/build-$name.log" 2>&1 )
  local rc=$? sz=0 sh=""
  if [ -f "$W/$name" ]; then sz=$(stat -c %s "$W/$name"); sh=$(sha256sum "$W/$name" | cut -d" " -f1); cp "$W/$name" "$BINDIR/$name"; fi
  python3 -c 'import json,sys; print(json.dumps({"arm":sys.argv[1],"rc":int(sys.argv[2]),"bytes":int(sys.argv[3]),"sha256":sys.argv[4],"build_command":sys.argv[5]}))' "$name" "$rc" "$sz" "$sh" "$cmd" >> "$SUM"
  echo "BUILD $name rc=$rc bytes=$sz sha=$sh"
}
ARMS="${*:-port1_q02 port1_q06}"
for a in $ARMS; do build "$a" "$SRCD/$a.cu"; done
if [ $# -ne 0 ]; then echo "BUILD_STAGE2_DONE $ARMS"; exit 0; fi
EXP02="651040bc6583dc0f970d96070deab47734ff39a5fb9cddb19c7560d3b5d969b5"
EXP06="086b9b5235d4723f7a412bf6ad3c31ad6b144b9c5241dc1e4af1e4928daab290"
A02=$(sha256sum "$BINDIR/port1_q02" 2>/dev/null | cut -d' ' -f1)
A06=$(sha256sum "$BINDIR/port1_q06" 2>/dev/null | cut -d' ' -f1)
{
  echo "# A/script-validation/rebuild-sha.txt  $(date -Is)"
  echo "expected_sha256 port1_q02=$EXP02"
  echo "actual_sha256   port1_q02=$A02"
  echo "expected_sha256 port1_q06=$EXP06"
  echo "actual_sha256   port1_q06=$A06"
  if [ "$A02" = "$EXP02" ] && [ "$A06" = "$EXP06" ]; then echo "verdict_SC2=NO_DRIFT"; else echo "verdict_SC2=DRIFT"; fi
  echo "workdir=$W  out=$BINDIR/<arm>"
  echo "cucc_cmd(verbatim from S9 manifest, 只换工作目录与输出名)="
  echo "$CUCC"
} > "$EVD/script-validation/rebuild-sha.txt"
head -5 "$EVD/script-validation/rebuild-sha.txt"
echo BUILD_STAGE1_DONE
