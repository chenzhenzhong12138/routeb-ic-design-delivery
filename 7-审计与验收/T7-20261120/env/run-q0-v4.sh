#!/bin/bash
# T7 round, attempt 4 (acceptance run): single q0 RTLSIM baseline run.
# Difference vs attempt 2: shim now also provides ld.lld -> lld and its bin dir is put on
# PATH, so clang -fuse-ld=lld (from POCL_VORTEX_LDFLAGS) can find the LLVM linker.
set -u
R='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
BUILD='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build'
BIN='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108/00/kernel-source-and-binary/native_nano'
IMG='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108/00/image/image.bin'
OCLDIR="$HOME/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
OUT="$HOME/t7-q0/out/q0-20261120T1802"
BUDGET=5400
export OCL_ICD_VENDORS="$HOME/t7-q0/icd"
export LD_LIBRARY_PATH="$OCLDIR:$R/9-GPU复现/rtlsim-optimization:$R/9-GPU复现/vortex/third_party/ramulator:$R/9-GPU复现/tools/chipstar/lib:$R/9-GPU复现/tools/pocl/lib:$BUILD/sw/runtime:$R/9-GPU复现/tools/llvm-vortex/lib:/usr/lib/x86_64-linux-gnu"
export POCL_IGNORE_CL_STD='1'
export POCL_VORTEX_XLEN='32'
export LLVM_PREFIX='/home/czz/t7-q0/shim/llvm'
export POCL_PATH_LLVM_SPIRV='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/llvm-vortex/bin/llvm-spirv'
export POCL_VORTEX_BINTOOL='OBJCOPY=/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/llvm-vortex/bin/llvm-objcopy /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/vortex/sw/kernel/scripts/vxbin.py'
export POCL_VORTEX_CFLAGS='-O2 -ffp-contract=off -I/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw --target=riscv32-unknown-elf -O3 -mcmodel=medany --sysroot=/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/riscv32-gnu-toolchain/riscv32-unknown-elf --gcc-toolchain=/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/riscv32-gnu-toolchain -fno-rtti -fno-exceptions -nostartfiles -nostdlib -fdata-sections -ffunction-sections -I/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw -I/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/hw -I/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/vortex/sw/kernel/include -DVX_CFG_XLEN=32 -DVX_CFG_XLEN_32 -DNDEBUG -D__VORTEX__ -Xclang -target-feature -Xclang +xvortex -Xclang -target-feature -Xclang +zicond -mllvm -disable-loop-idiom-all -march=rv32imaf -mabi=ilp32f'
export POCL_VORTEX_LDFLAGS='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/dcc89284535325e77db3315035b5bfbd571ddf7760d2aae014bbb42425f5254d/device_compat.o -fuse-ld=lld -Wl,-z,norelro -Wl,-Bstatic,--gc-sections,-T/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/vortex/sw/kernel/scripts/link32.ld,--defsym=STARTUP_ADDR=0x80000000 /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/dcc89284535325e77db3315035b5bfbd571ddf7760d2aae014bbb42425f5254d/kernel_compat/libvortex2.a -L/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/libc32/lib -lm -lc /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/libcrt32/lib/baremetal/libclang_rt.builtins-riscv32.a'
export PATH="$LLVM_PREFIX/bin:$PATH"
export LD_DEBUG=libs
export LD_DEBUG_OUTPUT="$OUT/lddebug"
export VORTEX_DRIVER=rtlsim
export VORTEX_PROFILING=0
export VORTEX_CP_POLL_TIMEOUT_S=1800
mkdir -p "$OUT"; cd "$OUT" || exit 9
{
  echo "round=T7 q0 baseline single RTLSIM (attempt 2)"
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "start_local=$(date -Is)"
  echo "timeout_budget_s=$BUDGET"
  echo "cmd=$BIN $IMG"
  echo "bin_sha256=$(sha256sum "$BIN" | cut -d' ' -f1)"
  echo "img_sha256=$(sha256sum "$IMG" | cut -d' ' -f1)"
  echo "ld_library_path=$LD_LIBRARY_PATH"
  echo "ocl_icd_vendors=$OCL_ICD_VENDORS"
  echo "ocl_loader=$(readlink -f "$OCLDIR/libOpenCL.so.1")"
  echo "pocl_icd=$(cat "$OCL_ICD_VENDORS/pocl.icd")"
  echo "ld_debug=libs (loader trace -> lddebug.<pid>)"
  echo "llvm_prefix=$LLVM_PREFIX"
  echo "clang=$(readlink -f "$LLVM_PREFIX/bin/clang")"
  echo "vortex_driver=$VORTEX_DRIVER"
} > meta.txt
S=$(date +%s%N)
timeout --signal=TERM --kill-after=60 "$BUDGET" "$BIN" "$IMG" > run.log 2>&1
rc=$?
E=$(date +%s%N)
wall_ms=$(( (E - S) / 1000000 ))
{ echo "exit=$rc"; echo "end_utc=$(date -u +%FT%TZ)"; echo "end_local=$(date -Is)"; echo "wall_ms=$wall_ms"; } >> meta.txt
printf '{"run_id":"%s","exit":%d,"wall_ms":%d,"timed_out":%s}\n' "$(basename "$OUT")" "$rc" "$wall_ms" "$([ $rc -eq 124 ] && echo true || echo false)" > result.json
echo "DONE rc=$rc wall_ms=$wall_ms" >> progress.txt
