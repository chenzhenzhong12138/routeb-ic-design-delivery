#!/bin/bash
# S11G-B 构建：控制臂(未改 S9 父版) + 候选臂(A 冻结)
# CUCC 参数逐字沿用 S9 manifest build_command.port1_q0{2,6}，只换源码名与输出名
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
TOOLS="$ROOT/tools"
RUN="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261126T082107Z-t11-s11-gpu-rne"
ACAND="$RUN/tasks/S11G-A/candidate/src"
S9SRC=/mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu/gpu/src
LIVE="$R/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu"
LIVERUN="$LIVE/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw/runtime"
OCLDIR="/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
EXZ="/mnt/d/RouteB-work/T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne"
EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne/B"
W="$EXZ/work"; LOGS="$EXZ/logs"; BINDIR="$EXZ/bin"; SRCD="$EXZ/src"
mkdir -p "$W" "$LOGS" "$BINDIR" "$SRCD" "$EVD/runs"
export HIP_CLANG_PATH="$ROOT/shim/llvm/bin"
export LD_LIBRARY_PATH="$TOOLS/llvm-vortex/lib:$OCLDIR"
export PATH="$ROOT/shim/llvm/bin:$PATH"
CUCC_BASE="$TOOLS/chipstar/bin/cucc -O2 -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs -std=c++17 -DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4 -DVX_CFG_FPU_TYPE=STD --offload-pointer-width=32 --hip-path=$TOOLS/chipstar -L$TOOLS/chipstar/lib -Wl,-rpath,$TOOLS/chipstar/lib -Wl,-rpath-link,$LIVERUN -Wl,-rpath-link,$TOOLS/pocl/lib -Wl,-rpath-link,$TOOLS/llvm-vortex/lib -O2 -I."
CUCC_TAIL="-L$OCLDIR -l:libOpenCL.so.1 -lpthread"

echo "=== SAMPLE $(date -Is) ==="
# ---- 源码落位（只拷贝，不编辑）----
cp "$S9SRC/port1_q02.cu" "$SRCD/ctrl_q02.cu"; cp "$S9SRC/port1_q06.cu" "$SRCD/ctrl_q06.cu"
cp "$ACAND/port1_q02.cu" "$SRCD/cand_q02.cu"; cp "$ACAND/port1_q06.cu" "$SRCD/cand_q06.cu"
echo "--- source sha256 ---"
sha256sum "$SRCD"/ctrl_q02.cu "$SRCD"/ctrl_q06.cu "$SRCD"/cand_q02.cu "$SRCD"/cand_q06.cu
echo "--- expected EXPSHA ---"
echo "EXPSHA ctrl_q02 549e7da10b547ebb078055fc53b3e07162b9483c4a4eb67a48900fa8c5cd0d1a"
echo "EXPSHA ctrl_q06 56c2dba2eb02b101bc24eb3d827d07765f9effabe73d206ca57200293d0f8f79"
echo "EXPSHA cand_q02 e9af7a4e"
echo "EXPSHA cand_q06 35de4ced"
# ---- 唯一差异 diff ----
echo "--- diff ctrl vs cand (q02) ---"
( cd "$SRCD" && diff -u ctrl_q02.cu cand_q02.cu > "$EVD/onecut-vs-port1.diff"; echo "diff_rc=$?"; wc -l < "$EVD/onecut-vs-port1.diff" )
echo "--- diff ctrl vs cand (q06) ---"
( cd "$SRCD" && diff -u ctrl_q06.cu cand_q06.cu > "$EXZ/logs/diff-q06.diff"; echo "diff_rc=$?"; wc -l < "$EXZ/logs/diff-q06.diff" )
echo "--- diff line census q02 ---"
grep -c '^+[^+]' "$EVD/onecut-vs-port1.diff" || true
grep -c '^-[^-]' "$EVD/onecut-vs-port1.diff" || true
echo "--- q02 vs q06 candidate macro-only check ---"
diff <(grep -E 'USER_UTF8_SIZE|PROMPT_TOKENS_U32_SIZE|PROMPT_TOKENS ' "$SRCD/cand_q02.cu") <(grep -E 'USER_UTF8_SIZE|PROMPT_TOKENS_U32_SIZE|PROMPT_TOKENS ' "$SRCD/cand_q06.cu") | head -30
echo "--- full cand q02 vs q06 diff lines ---"
( diff "$SRCD/cand_q02.cu" "$SRCD/cand_q06.cu" | wc -l )
# ---- 构建 ----
: > "$LOGS/build-summary.jsonl"
build() {
  local name="$1"
  cp "$SRCD/$name.cu" "$W/$name.cu"
  local cmd="$CUCC_BASE $name.cu -o $name $CUCC_TAIL"
  ( cd "$W" && timeout 900 bash -c "$cmd" > "$LOGS/build-$name.log" 2>&1 )
  local rc=$? sz=0 sh=""
  if [ -f "$W/$name" ]; then sz=$(stat -c %s "$W/$name"); sh=$(sha256sum "$W/$name" | cut -d" " -f1); cp "$W/$name" "$BINDIR/$name"; fi
  python3 -c "import json,sys; print(json.dumps({'name':sys.argv[1],'rc':int(sys.argv[2]),'bin_bytes':int(sys.argv[3]),'bin_sha256':sys.argv[4],'cucc_cmd':sys.argv[5]},ensure_ascii=False))" "$name" "$rc" "$sz" "$sh" "$cmd" >> "$LOGS/build-summary.jsonl"
  echo "BUILD $name rc=$rc bytes=$sz sha=$sh"
}
build ctrl_q02
build ctrl_q06
build cand_q02
build cand_q06
echo "--- build summary ---"
cat "$LOGS/build-summary.jsonl"
echo "--- images ---"
for q in 02 06; do f=/home/czz/t10/img/q$q/image.bin; sha256sum "$f" 2>/dev/null || echo "MISSING $f"; done
echo "--- rtlsim .so ---"
for f in "$R/9-GPU复现/rtlsim-optimization"/*.so*; do [ -f "$f" ] && echo "$(sha256sum "$f" | cut -d' ' -f1) $(stat -c %s "$f") $f"; done
echo "BUILD_ALL_DONE $(date -Is)"
