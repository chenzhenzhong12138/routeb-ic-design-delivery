#!/bin/bash
# S12G-B 修复轮 1 运行脚本：环境/flock/ps/maps/PATS/顺序逐字沿用 r0 的 s12b_run.sh
# 唯一改动：输出根改为 runs-r1/，且对运行时写出的 ramulator.stats.log 只读不覆盖（R-B1）
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
TOOLS="$ROOT/tools"; RT="$R/9-GPU复现/rtlsim-optimization"
LIVE="$R/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu"
BUILD="$LIVE/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build"
DCC="$ROOT/build/dcc89284535325e77db3315035b5bfbd571ddf7760d2aae014bbb42425f5254d"
OCLDIR="/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"
EVD="$R/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B"
RUNS="$EVD/runs-r1"
BIN="$EXZ/bin/b"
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
PATS='rtlsim|vortex|native_nano|Vsim|port1_q[0-9]|cucc|micro_s12|probe_s12|cand_q[0-9]|cand_s12|ctrl_q[0-9]|ctrl_s12|s12a_|s12b_'
snap() {
  local f="$1" l="$2"
  { echo "=== $l $(date -Is) ==="
    ps -eo pid,etimes,args | grep -Ei "$PATS" | grep -v grep || echo "NONE (no matching process)"; } >> "$f"
}
exec 9>"$EXZ/gpu.lock"
flock -w 300 9 || { echo "LOCK_BUSY $(date -Is)"; exit 9; }
echo "LOCK_ACQUIRED $(date -Is) pid=$$" > "$EXZ/logs/b/gpu-lock-r1.txt"
snap "$EVD/ps-snapshots-r1.txt" "B-r1-GLOBAL-before-all"
runone() {
  local tag="$1" q="$2" bin="$3"
  local IMG="/home/czz/t10/img/q$q/image.bin"
  local OUT="$RUNS/$tag"
  mkdir -p "$OUT"
  { echo "tag=$tag q=$q bin=$bin"
    echo "img=$IMG"
    echo "img_sha256=$(sha256sum "$IMG" | cut -d' ' -f1)"
    echo "bin_sha256=$(sha256sum "$bin" | cut -d' ' -f1)"
    echo "bin_bytes=$(stat -c %s "$bin")"
    echo "env_VORTEX_DRIVER=$VORTEX_DRIVER env_VORTEX_PROFILING=$VORTEX_PROFILING POCL_VORTEX_XLEN=$POCL_VORTEX_XLEN"
    echo "start=$(date -Is)"; } > "$OUT/launch.txt"
  snap "$OUT/launch.txt" "ps-before:$tag"
  cd "$OUT" || return 3
  local t0=$(date +%s.%N)
  "$bin" "$IMG" > run.log 2>&1 &
  local pid=$!
  echo "launcher_pid=$pid" >> launch.txt
  local maps_ok=0
  for i in $(seq 1 90); do
    if [ -r /proc/$pid/maps ] && grep -qE 'librtlsim\.so|libvortex-rtlsim\.so' /proc/$pid/maps 2>/dev/null; then
      { echo "=== MAPS_HIT $(date -Is) pid=$pid etimes=$(ps -o etimes= -p $pid 2>/dev/null | tr -d ' ') ==="
        echo "--- /proc/$pid/cmdline ---"; tr '\0' ' ' < /proc/$pid/cmdline; echo
        echo "--- ps -eo pid,etimes,args ---"; ps -eo pid,etimes,args | grep -E "^ *$pid " || true
        echo "--- /proc/$pid/maps (rtlsim/ramulator/pocl/chipstar) ---"
        grep -E 'librtlsim|libvortex-rtlsim|ramulator|pocl|libCHIP|libOpenCL' /proc/$pid/maps; } > "$OUT/maps-window.txt" 2>&1
      maps_ok=1; break
    fi
    sleep 1
  done
  [ "$maps_ok" = 1 ] || echo "MAPS_MISS pid=$pid" > "$OUT/maps-window.txt"
  wait $pid; local rc=$?
  local t1=$(date +%s.%N)
  { echo "end=$(date -Is)"; echo "rc=$rc"; } >> launch.txt
  snap "$OUT/launch.txt" "ps-after:$tag"
  grep -a "^STUDENT_NATIVE_TOKEN" run.log > tokenlines.txt 2>/dev/null || true
  grep -aE "^S12_PROBE" run.log > probelines.txt 2>/dev/null || true
  # R-B1：ramulator.stats.log 由运行时在当前目录写出，只读不覆盖
  if [ -s ramulator.stats.log ]; then
    cp -p ramulator.stats.log ramulator.stats.runtime.log
    echo "RUNTIME_STATS_OK bytes=$(stat -c %s ramulator.stats.log)" >> launch.txt
  else
    echo "该腿 ramulator.stats.log 缺失或为空（运行时未写出）：rc=$rc，run.log 行数=$(wc -l < run.log)" > ramulator-stats-missing.txt
    echo "RUNTIME_STATS_MISSING" >> launch.txt
  fi
  grep -ai "ramulator" run.log > ramulator-grep.txt 2>/dev/null || true
  python3 - "$tag" "$rc" "$t0" "$t1" <<'PYEOF'
import json,re,sys,hashlib
tag,rc,t0,t1=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
t=open("run.log",encoding="utf-8",errors="replace").read()
toks=[int(m.group(1)) for m in re.finditer(r"STUDENT_NATIVE_TOKEN step=\d+ token=(\d+)",t)]
perf=re.search(r"PERF: instrs=(\d+), cycles=(\d+), IPC=([0-9.]+)",t)
res={"tag":tag,"exit":rc,"tokens":toks,"steps":len(toks),
     "instrs":int(perf.group(1)) if perf else None,"cycles":int(perf.group(2)) if perf else None,
     "ipc":float(perf.group(3)) if perf else None,
     "host_seconds":round(t1-t0,2),
     "tokenlines_sha256":hashlib.sha256(open("tokenlines.txt","rb").read()).hexdigest()}
st=re.search(r"(?m)^STUDENT_NATIVE_GPU.*$",t)
if st: res["status_line"]=st.group(0).strip()
json.dump(res,open("result.json","w"),indent=1)
print("RESULT",tag,"rc=",rc,"toks=",toks,"cycles=",res["cycles"],"instrs=",res["instrs"],"host=",res["host_seconds"])
PYEOF
}
runone ctrl_q02     02 "$BIN/ctrl_s12_q02"
runone cand_q02     02 "$BIN/cand_s12_q02"
runone ctrl_q02/rep2 02 "$BIN/ctrl_s12_q02"
runone cand_q02/rep2 02 "$BIN/cand_s12_q02"
runone ctrl_q06     06 "$BIN/ctrl_s12_q06"
runone cand_q06     06 "$BIN/cand_s12_q06"
runone ctrl_q06/rep2 06 "$BIN/ctrl_s12_q06"
runone cand_q06/rep2 06 "$BIN/cand_s12_q06"
snap "$EVD/ps-snapshots-r1.txt" "B-r1-GLOBAL-after-all"
echo GPU_RUN_R1_DONE $(date -Is)
