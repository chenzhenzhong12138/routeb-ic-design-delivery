#!/bin/bash
# S11G-B 运行：环境变量逐字沿用 S9 gpurun-s9b.sh；单实例串行 + flock
# 顺序 ctrl_q02 -> cand_q02 -> ctrl_q02/rep2 -> cand_q02/rep2 -> q06 同构：同题相邻，减少漂移
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
TOOLS="$ROOT/tools"; RT="$R/9-GPU复现/rtlsim-optimization"
LIVE="$R/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu"
BUILD="$LIVE/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build"
DCC="$ROOT/build/dcc89284535325e77db3315035b5bfbd571ddf7760d2aae014bbb42425f5254d"
OCLDIR="/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
EXZ="/mnt/d/RouteB-work/T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne"
EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne/B"
BINDIR="$EXZ/bin"; RUNS="$EVD/runs"; LOGS="$EXZ/logs"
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
PATS='rtlsim|vortex|native_nano|s11b_|port1_q[0-9]|port_q[0-9]|attr[0-9]|micro_s11a'
snap() {
  local out
  out=$(ps -eo pid,etimes,args | grep -Ei "$PATS" | grep -v grep || true)
  { echo "=== $2 $(date -Is) ==="
    if [ -z "$out" ]; then echo "NONE (no matching process)"; else echo "$out"; fi
  } >> "$1"
}
exec 9>"$EXZ/gpu.lock"
flock -w 60 9 || { echo "LOCK_BUSY $(date -Is)"; exit 9; }
echo "LOCK_ACQUIRED $(date -Is) pid=$$" > "$LOGS/b-lock.txt"
snap "$EVD/ps-snapshots.txt" "GLOBAL-before-all"
runone() {
  local label="$1" outsub="$2" q="$3" bin="$4"
  local IMG="/home/czz/t10/img/q$q/image.bin"
  local OUT="$RUNS/$outsub"
  mkdir -p "$OUT"
  { echo "tag=$label q=$q bin=$bin"; echo "img=$IMG"; echo "img_sha256=$(sha256sum "$IMG" | cut -d' ' -f1)"; echo "bin_sha256=$(sha256sum "$bin" | cut -d' ' -f1)"; echo "start=$(date -Is)"; } > "$OUT/launch.txt"
  snap "$EVD/ps-snapshots.txt" "before:$label"
  snap "$OUT/launch.txt" "ps-before:$label"
  cd "$OUT" || return
  /usr/bin/time -f "%e" -o hosttime.txt timeout 1800 "$bin" "$IMG" > run.log 2>&1
  local rc=$?
  { echo "end=$(date -Is)"; echo "rc=$rc"; } >> launch.txt
  snap "$EVD/ps-snapshots.txt" "after:$label"
  snap "$OUT/launch.txt" "ps-after:$label"
  grep -a "^STUDENT_NATIVE_TOKEN" run.log > tokenlines.txt 2>/dev/null || true
  python3 - "$label" "$rc" <<PYEOF
import json,re,sys
tag,rc=sys.argv[1],int(sys.argv[2])
t=open("run.log",encoding="utf-8",errors="replace").read()
toks=[int(m.group(1)) for m in re.finditer(r"STUDENT_NATIVE_TOKEN step=\d+ token=(\d+)",t)]
perf=re.search(r"PERF: instrs=(\d+), cycles=(\d+), IPC=([0-9.]+)",t)
res={"tag":tag,"exit":rc,"tokens":toks,"steps":len(toks),
     "instrs":int(perf.group(1)) if perf else None,"cycles":int(perf.group(2)) if perf else None,
     "ipc":float(perf.group(3)) if perf else None}
st=re.search(r"(?m)^STUDENT_NATIVE_GPU .*$",t)
if st: res["status_line"]=st.group(0).strip()
try: res["host_seconds"]=float(open("hosttime.txt").read().strip())
except Exception: res["host_seconds"]=None
json.dump(res,open("result.json","w"),indent=1)
print(tag,"rc=",rc,"toks=",toks,"cycles=",res.get("cycles"),"instrs=",res.get("instrs"),"host=",res.get("host_seconds"))
PYEOF
}
runone ctrl_q02     ctrl_q02    02 "$BINDIR/ctrl_q02"
runone cand_q02     cand_q02    02 "$BINDIR/cand_q02"
runone ctrl_q02/rep2 ctrl_q02/rep2 02 "$BINDIR/ctrl_q02"
runone cand_q02/rep2 cand_q02/rep2 02 "$BINDIR/cand_q02"
runone ctrl_q06     ctrl_q06    06 "$BINDIR/ctrl_q06"
runone cand_q06     cand_q06    06 "$BINDIR/cand_q06"
runone ctrl_q06/rep2 ctrl_q06/rep2 06 "$BINDIR/ctrl_q06"
runone cand_q06/rep2 cand_q06/rep2 06 "$BINDIR/cand_q06"
snap "$EVD/ps-snapshots.txt" "GLOBAL-after-all"
echo "--- run dirs ---"
for d in ctrl_q02 cand_q02 ctrl_q06 cand_q06; do for s in . rep2; do echo "## $d/$s"; ls -l "$RUNS/$d/$s" | tail -n +2; done; done
echo GPU_RUN_DONE $(date -Is)
