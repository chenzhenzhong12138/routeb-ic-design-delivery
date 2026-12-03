#!/bin/bash
# S11G-A 运行：逐字沿用 S9 gpurun-s9b.sh 的环境变量，只换可执行名与运行目录
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
TOOLS="$ROOT/tools"; RT="$R/9-GPU复现/rtlsim-optimization"
LIVE="$R/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu"
BUILD="$LIVE/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build"
DCC="$ROOT/build/dcc89284535325e77db3315035b5bfbd571ddf7760d2aae014bbb42425f5254d"
OCLDIR="/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
EXZ="/mnt/d/RouteB-work/T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne"
EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne"
BINDIR="$EXZ/bin"; RUNS="$EXZ/runs"
export OCL_ICD_VENDORS="$ROOT/icd"
export LD_LIBRARY_PATH="$OCLDIR:$RT:$R/9-GPU复现/vortex/third_party/ramulator:$TOOLS/chipstar/lib:$TOOLS/pocl/lib:$BUILD/sw/runtime:$TOOLS/llvm-vortex/lib:/usr/lib/x86_64-linux-gnu"
export LLVM_PREFIX="$ROOT/shim/llvm"; export PATH="$LLVM_PREFIX/bin:$PATH"
export POCL_IGNORE_CL_STD=1 POCL_VORTEX_XLEN=32
export POCL_PATH_LLVM_SPIRV="$TOOLS/llvm-vortex/bin/llvm-spirv"
export POCL_VORTEX_BINTOOL="OBJCOPY=$TOOLS/llvm-vortex/bin/llvm-objcopy $R/9-GPU复现/vortex/sw/kernel/scripts/vxbin.py"
export POCL_VORTEX_CFLAGS="-O2 -ffp-contract=off -I$BUILD/sw --target=riscv32-unknown-elf -O3 -mcmodel=medany --sysroot=$TOOLS/riscv32-gnu-toolchain/riscv32-unknown-elf --gcc-toolchain=$TOOLS/riscv32-gnu-toolchain -fno-rtti -fno-exceptions -nostartfiles -nostdlib -fdata-sections -ffunction-sections -I$BUILD/sw -I$BUILD/hw -I$R/9-GPU复现/vortex/sw/kernel/include -DVX_CFG_XLEN=32 -DVX_CFG_XLEN_32 -DNDEBUG -D__VORTEX__ -Xclang -target-feature -Xclang +xvortex -Xclang -target-feature -Xclang +zicond -mllvm -disable-loop-idiom-all -march=rv32imaf -mabi=ilp32f"
export POCL_VORTEX_LDFLAGS="$DCC/device_compat.o -fuse-ld=lld -Wl,-z,norelro -Wl,-Bstatic,--gc-sections,-T$R/9-GPU复现/vortex/sw/kernel/scripts/link32.ld,--defsym=STARTUP_ADDR=0x80000000 $DCC/kernel_compat/libvortex2.a -L$TOOLS/libc32/lib -lm -lc $TOOLS/libcrt32/lib/baremetal/libclang_rt.builtins-riscv32.a"
export VORTEX_DRIVER=rtlsim VORTEX_PROFILING=0 VORTEX_CP_POLL_TIMEOUT_S=1800
mkdir -p "$RUNS"
PATS="rtlsim|vortex|native_nano|port1_q[0-9]|port_q[0-9]|attr[0-9]|micro_s11a|micro"
snap() {
  local out
  out=$(ps -eo pid,etimes,args | grep -Ei "$PATS" | grep -v grep || true)
  { echo "=== $2 $(date -Is) ==="
    if [ -z "$out" ]; then echo "NONE (no matching process)"; else echo "$out"; fi
  } >> "$1"
}
exec 9>"$ROOT/gpu.lock"
flock -w 60 9 || { echo "LOCK_BUSY $(date -Is)"; exit 9; }
echo "LOCK_ACQUIRED $(date -Is) pid=$$" > "$EXZ/logs/lock.txt"
TAG="${1:-micro_s11a}"
BIN="${2:-$BINDIR/micro_s11a}"
OUT="$RUNS/$TAG"; mkdir -p "$OUT"
{ echo "tag=$TAG"; echo "bin=$BIN"; echo "bin_sha256=$(sha256sum "$BIN" | cut -d' ' -f1)"; echo "start=$(date -Is)"; } > "$OUT/launch.txt"
snap "$OUT/launch.txt" "ps-before:$TAG"
snap "$EVD/A/micro/ps.txt" "before:$TAG"
cd "$OUT" || exit 3
/usr/bin/time -f "%e" -o hosttime.txt timeout 1800 "$BIN" > run.log 2>&1
rc=$?
{ echo "end=$(date -Is)"; echo "rc=$rc"; } >> launch.txt
snap "$OUT/launch.txt" "ps-after:$TAG"
snap "$EVD/A/micro/ps.txt" "after:$TAG"
echo "RUN $TAG rc=$rc host=$(cat hosttime.txt 2>/dev/null)"
grep -a "^S11_MICRO" run.log || true
mkdir -p "$EVD/A/micro"
cp run.log "$EVD/A/micro/run-$TAG.log" 2>/dev/null
echo RUN_DONE $(date -Is)
