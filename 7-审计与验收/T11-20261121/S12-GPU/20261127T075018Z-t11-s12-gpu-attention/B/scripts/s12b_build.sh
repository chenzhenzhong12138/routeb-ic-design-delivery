#!/bin/bash
# S12G-B 构建：控制臂用 S11 未改源码（cand_q02.cu / cand_q06.cu）重建；候选臂只复制 A 冻结二进制的字节相同副本并改文件名（纳入 PATS）
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
ROOT=/home/czz/t11s9gpu-20261125T195013Z
EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"
EVD="$R/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B"
S11B="$R/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne/B"
mkdir -p "$EXZ/src/ctrl" "$EXZ/bin/b" "$EXZ/logs/b" "$EVD/runs" "$EVD/raw"
export HIP_CLANG_PATH="$ROOT/shim/llvm/bin"
export LD_LIBRARY_PATH="$ROOT/tools/llvm-vortex/lib:/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu"
export PATH="$ROOT/shim/llvm/bin:$PATH"
CUCC='/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/bin/cucc -O2 -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs -std=c++17 -DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4 -DVX_CFG_FPU_TYPE=STD --offload-pointer-width=32 --hip-path=/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar -L/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/lib -Wl,-rpath,/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/lib -Wl,-rpath-link,/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build/sw/runtime -Wl,-rpath-link,/home/czz/t11s9gpu-20261125T195013Z/tools/pocl/lib -Wl,-rpath-link,/home/czz/t11s9gpu-20261125T195013Z/tools/llvm-vortex/lib -O2 -I.'
build() {
  local D="$1" SRC="$2" OUT="$3" LOG="$4"
  { echo "=== build start $(date -Is) cwd=$D src=$SRC out=$OUT"
    echo "CMD_VERBATIM: $CUCC \"$SRC\" -o \"$OUT\" -L/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu -l:libOpenCL.so.1 -lpthread"; } > "$LOG"
  ( cd "$D" && eval "$CUCC \"$SRC\" -o \"$OUT\" -L/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu -l:libOpenCL.so.1 -lpthread" >> "$LOG" 2>&1 )
  local rc=$?
  echo "BUILD_RC=$rc" >> "$LOG"
  [ -f "$OUT" ] && { echo "OUT_SHA=$(sha256sum "$OUT" | cut -d' ' -f1)" >> "$LOG"; echo "OUT_BYTES=$(stat -c %s "$OUT")" >> "$LOG"; }
  echo "=== build end $(date -Is)" >> "$LOG"
  return $rc
}
# 控制臂源码：逐字 copy -p，不编辑（B 不得改 S11 只读件，也不做第二刀）
cp -p "$S11B/src/cand_q02.cu" "$EXZ/src/ctrl/ctrl_s12_q02.cu"; echo "SRCCOPY_Q02_RC=$?"
cp -p "$S11B/src/cand_q06.cu" "$EXZ/src/ctrl/ctrl_s12_q06.cu"; echo "SRCCOPY_Q06_RC=$?"
echo "ctrl_q02_src_sha=$(sha256sum "$EXZ/src/ctrl/ctrl_s12_q02.cu" | cut -d' ' -f1)"
echo "ctrl_q06_src_sha=$(sha256sum "$EXZ/src/ctrl/ctrl_s12_q06.cu" | cut -d' ' -f1)"
build "$EXZ/src/ctrl" ctrl_s12_q02.cu "$EXZ/bin/b/ctrl_s12_q02" "$EVD/raw/build-ctrl-q02.log"; echo "BUILD_CTRL_Q02_RC=$?"
build "$EXZ/src/ctrl" ctrl_s12_q06.cu "$EXZ/bin/b/ctrl_s12_q06" "$EVD/raw/build-ctrl-q06.log"; echo "BUILD_CTRL_Q06_RC=$?"
# 候选臂：A 冻结二进制 → 字节相同副本（仅文件名，便于 PATS 命中 cand_s12_*）
for q in 02 06; do
  cp -p "$EXZ/bin/cand_q${q}_s12" "$EXZ/bin/b/cand_s12_q$q"; echo "CANDCOPY_Q${q}_RC=$?"
  echo "cand_q$q A冻结sha=$(sha256sum "$EXZ/bin/cand_q${q}_s12" | cut -d' ' -f1)"
  echo "cand_s12_q$q 运行件sha=$(sha256sum "$EXZ/bin/b/cand_s12_q$q" | cut -d' ' -f1)"
done
ls -l "$EXZ/bin/b" | tail -n +2
echo BUILD_ALL_DONE $(date -Is)
