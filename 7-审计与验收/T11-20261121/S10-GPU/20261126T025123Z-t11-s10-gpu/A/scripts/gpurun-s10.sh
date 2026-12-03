#!/bin/bash
# S10G-A 运行脚本：S9b 的副本，三处修正（详见 candidate/notes.md）：
#   1) 状态解析只认 ^STUDENT_NATIVE_GPU status=<int> count=<int> 与 ^STUDENT_NATIVE_GPU_COMPLETE count=<int>；
#      S9 用 ^.*STATUS.*$ 会抓到编译告警/线程提示行（见 A/script-validation/status-parse.csv）。
#   2) 单实例识别按本轮程序名（port1_* / port2_* / attr3_* / probe_*），并记录真实 PID 与起止时间；
#      运行中取一次 ps 快照，快照里必须有该 arm 的匹配行。
#   3) 证据根换成 A/，每次运行前先确认没有同类进程残留（SC9 机械可判）。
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
mkdir -p "$RUNS" "$EVD/runs"
# 只匹配本轮程序名（+ 驱动本身），不抓 rtlsim/vortex 解释器进程，避免空表或误报。
# 清单来源：本轮实际运行的 arm 名（gpu/bin 下的 arm）——
#   port1_q02/port1_q06（无插桩主指标）、port_q02/port_q06（无插桩父代码体，SC3 分母）、
#   attr3_q02/attr3_q06（四子段探针）；另预留 port2_q*（B 包）与 probe_*（后续采样）。
# r1 修复：r0 漏了 port_q[0-9]+ → port_q02/q06 的 ps-during 为空（tester P2 / E6），此处补齐。
PATS="(^|/)(port1_q[0-9]+|port2_q[0-9]+|port_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)|(^|/)native_nano( |$)"
pssnap() { ps -eo pid,etimes,args | grep -E "$PATS" | grep -v grep; }
exec 9>"$ROOT/gpu-s10.lock"
flock -w 30 9 || { echo "LOCK_BUSY $(date -Is)"; exit 9; }
PRE=$(pssnap)
if [ -n "$PRE" ]; then echo "SC9_ABORT residual process:"; echo "$PRE"; exit 8; fi
runone() {
  local name="$1" q="$2" tag="$3"
  local IMG="/home/czz/t10/img/q$q/image.bin"
  local OUT="$RUNS/$tag"
  mkdir -p "$OUT"
  { echo "arm=$name"; echo "tag=$tag"; echo "q=$q"; echo "bin=$BINDIR/$name"; echo "img=$IMG"
    echo "start=$(date -Is)"; } > "$OUT/launch.txt"
  ( cd "$OUT" && /usr/bin/time -f "%e" -o hosttime.txt timeout 1800 "$BINDIR/$name" "$IMG" > run.log 2>&1 ) &
  local wpid=$!
  sleep 4
  local pid=$(pgrep -f "$BINDIR/$name" | head -1)
  { echo "pid=$pid"; echo "ps_cmd=ps -eo pid,etimes,args | grep -E '$PATS' | grep -v grep"; echo "--- ps-during $(date -Is) ---"; pssnap; } >> "$OUT/launch.txt"
  wait $wpid; local rc=$?
  { echo "end=$(date -Is)"; echo "rc=$rc"; echo "--- ps-after $(date -Is) ---"; pssnap; } >> "$OUT/launch.txt"
  grep -a "^STUDENT_NATIVE_TOKEN" run.log > "$OUT/tokenlines.txt" 2>/dev/null
  python3 - "$tag" "$rc" "$OUT" <<'PYEOF'
import json,re,sys
tag,rc,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]
t=open(out+"/run.log",encoding="utf-8",errors="replace").read()
toks=[int(m.group(1)) for m in re.finditer(r"(?m)^STUDENT_NATIVE_TOKEN step=\d+ token=(\d+)",t)]
perf=re.search(r"PERF: instrs=(\d+), cycles=(\d+), IPC=([0-9.]+)",t)
res={"tag":tag,"exit":rc,"tokens":toks,"steps":len(toks),
     "instrs":int(perf.group(1)) if perf else None,"cycles":int(perf.group(2)) if perf else None,
     "ipc":float(perf.group(3)) if perf else None}
# 严格状态解析：只认行首的 STUDENT_NATIVE_GPU status= 与 STUDENT_NATIVE_GPU_COMPLETE count=
st=re.search(r"(?m)^STUDENT_NATIVE_GPU status=(-?\d+) count=(\d+)$",t)
cp=re.search(r"(?m)^STUDENT_NATIVE_GPU_COMPLETE count=(\d+)",t)
res["status"]=int(st.group(1)) if st else None
res["status_count"]=int(st.group(2)) if st else None
res["complete_count"]=int(cp.group(1)) if cp else None
res["status_line"]=st.group(0).strip() if st else None
res["complete_line"]=cp.group(0).strip() if cp else None
sec=re.search(r"(?m)^STUDENT_NATIVE_SECTION (.*)$",t)
if sec: res["sections"]=dict(x.split("=") for x in sec.group(1).split())
gen=re.search(r"(?m)^STUDENT_NATIVE_GEN_CYCLE end=(\d+)",t)
if gen: res["gen_cycle"]=int(gen.group(1))
sc=re.findall(r"(?m)^STUDENT_NATIVE_STEP_CYCLE step=\d+ cycle=(\d+)",t)
if sc: res["step_cycles"]=[int(x) for x in sc]
sub=[]
for m in re.finditer(r"(?m)^STUDENT_NATIVE_SUB phase=(\w+) rows=(\d+) s1=(\d+) s2=(\d+) s3=(\d+) s4=(\d+) outer_call=(\d+) outer_row=(\d+)$",t):
    k=["phase","rows","s1","s2","s3","s4","outer_call","outer_row"]
    sub.append({kk:(m.group(i+1) if kk=="phase" else int(m.group(i+1))) for i,kk in enumerate(k)})
if sub: res["sub"]=sub
try: res["host_seconds"]=float(open(out+"/hosttime.txt").read().strip())
except Exception: res["host_seconds"]=None
json.dump(res,open(out+"/result.json","w"),indent=1)
print(tag,"rc=",rc,"status=",res["status"],"complete=",res["complete_count"],"toks=",toks,"cycles=",res.get("cycles"),"instrs=",res.get("instrs"),"host=",res.get("host_seconds"))
PYEOF
  echo "RUN_DONE $tag $(date -Is)"
}
# 串行：q02 无插桩两次（噪声 R）→ q06 无插桩一次 → q02/q06 探针各一次
runone port1_q02 02 q02_port1_r1
runone port1_q02 02 q02_port1_r2
runone port1_q06 06 q06_port1_r1
# port_q02/q06 = S9 的无插桩父版（原样复制 S9 二进制，不重建），用来把探针扰动与"代码差异"分开
runone port_q02 02 q02_port_r1
runone port_q06 06 q06_port_r1
runone attr3_q02 02 q02_attr3
runone attr3_q06 06 q06_attr3
echo GPU_RUN_ALL_DONE $(date -Is)
