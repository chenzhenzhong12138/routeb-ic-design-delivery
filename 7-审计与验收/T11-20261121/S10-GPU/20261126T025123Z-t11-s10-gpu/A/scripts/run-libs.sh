#!/bin/bash
# T2.3 唯一允许的新运行：LD_DEBUG=libs + 修好的 ps 正则，跑 port1_q02（同一二进制），arm 名 port1_q02_libs。
# 目的：把 E1「实际加载的 RTLSIM」与 E6「运行中 ps 实测」从推断变成实测。
# 不覆盖任何既有 arm；cycles/token 必须与 round 0（5,007,746 / S9 token 行）完全一致，否则 BLOCKED。
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
TOOLS="$ROOT/tools"; RT="$R/9-GPU复现/rtlsim-optimization"
LIVE="$R/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu"
BUILD="$LIVE/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build"
DCC="$ROOT/build/dcc89284535325e77db3315035b5bfbd571ddf7760d2aae014bbb42425f5254d"
OCLDIR="/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
EXZ="/mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu"
EVD="$R/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A"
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
# 与修好的 gpurun-s10.sh 同一份 PATS（含 port_q[0-9]+）
PATS="(^|/)(port1_q[0-9]+|port2_q[0-9]+|port_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)|(^|/)native_nano( |$)"
pssnap() { ps -eo pid,etimes,args | grep -E "$PATS" | grep -v grep; }
exec 9>"$ROOT/gpu-s10.lock"
flock -w 30 9 || { echo "LOCK_BUSY $(date -Is)"; exit 9; }
PRE=$(pssnap)
if [ -n "$PRE" ]; then echo "SC9_ABORT residual:"; echo "$PRE"; exit 8; fi
OUT="$RUNS/port1_q02_libs"; mkdir -p "$OUT"
IMG=/home/czz/t10/img/q02/image.bin
{ echo "arm=port1_q02_libs"; echo "tag=port1_q02_libs"; echo "q=02"
  echo "bin=$BINDIR/port1_q02"; echo "note=同一二进制（不重建），仅加 LD_DEBUG=libs"; echo "img=$IMG"
  echo "start=$(date -Is)"; } > "$OUT/launch.txt"
( cd "$OUT" && LD_DEBUG=libs /usr/bin/time -f "%e" -o hosttime.txt timeout 1800 "$BINDIR/port1_q02" "$IMG" > run.log 2> ld-debug.log ) &
WPID=$!
sleep 4
PID=$(pgrep -f "$BINDIR/port1_q02" | head -1)
{ echo "pid=$PID"
  echo "ps_cmd=ps -eo pid,etimes,args | grep -E '$PATS' | grep -v grep"
  echo "--- ps-during $(date -Is) ---"; pssnap; } >> "$OUT/launch.txt"
wait $WPID; RC=$?
{ echo "end=$(date -Is)"; echo "rc=$RC"; echo "--- ps-after $(date -Is) ---"; pssnap; } >> "$OUT/launch.txt"
grep -a "^STUDENT_NATIVE_TOKEN" "$OUT/run.log" > "$OUT/tokenlines.txt"
python3 - "$OUT" "$RC" <<'PYEOF'
import json,re,sys
out,rc=sys.argv[1],int(sys.argv[2])
t=open(out+"/run.log",encoding="utf-8",errors="replace").read()
toks=[int(m.group(1)) for m in re.finditer(r"(?m)^STUDENT_NATIVE_TOKEN step=\d+ token=(\d+)",t)]
perf=re.search(r"PERF: instrs=(\d+), cycles=(\d+), IPC=([0-9.]+)",t)
st=re.search(r"(?m)^STUDENT_NATIVE_GPU status=(-?\d+) count=(\d+)$",t)
cp=re.search(r"(?m)^STUDENT_NATIVE_GPU_COMPLETE count=(\d+)",t)
res={"tag":"port1_q02_libs","exit":rc,"tokens":toks,"steps":len(toks),
     "instrs":int(perf.group(1)) if perf else None,"cycles":int(perf.group(2)) if perf else None,
     "ipc":float(perf.group(3)) if perf else None,
     "status":int(st.group(1)) if st else None,"status_count":int(st.group(2)) if st else None,
     "complete_count":int(cp.group(1)) if cp else None,
     "status_line":st.group(0).strip() if st else None,"complete_line":cp.group(0).strip() if cp else None,
     "ld_debug":"ld-debug.log"}
try: res["host_seconds"]=float(open(out+"/hosttime.txt").read().strip())
except Exception: res["host_seconds"]=None
json.dump(res,open(out+"/result.json","w"),indent=1)
print("RUN port1_q02_libs rc=",rc,"cycles=",res["cycles"],"instrs=",res["instrs"],"status=",res["status"],"tokens=",toks,"host=",res["host_seconds"])
PYEOF
echo "--- dlopen 实测（ld-debug.log 里 file= 行，按绝对路径去重）---"
grep -oE "file=[^ ]+\.so[^ ]*" "$OUT/ld-debug.log" | sed 's/^file=//' | sort -u | grep -E "libCHIP|librtlsim|libvortex-rtlsim|libpocl|libOpenCL|ramulator" | tee "$EVD/rtlsim-dlopen.txt"
for f in $(cat "$EVD/rtlsim-dlopen.txt"); do [ -f "$f" ] && printf "  sha256=%s bytes=%s %s\n" "$(sha256sum "$f"|cut -d' ' -f1)" "$(stat -c %s "$f")" "$f"; done
echo RUN_LIBS_DONE $(date -Is)
