#!/bin/bash
# S12G-A 反汇编：rv32 设备口径（-O2 与设备 CFLAGS -O3 各一份）
set -u
T=/home/czz/t11s9gpu-20261125T195013Z/tools
EXZ="/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention"; EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention"
OUT="$EXZ/disasm"; mkdir -p "$OUT"; cd "$OUT" || exit 3
CLANG=""; for c in "$T/llvm-vortex/bin/clang-20" "$T/llvm-vortex/bin/clang" "$T/shim/llvm/bin/clang"; do [ -x "$c" ] && { CLANG="$c"; break; }; done
OD="$T/llvm-vortex/bin/llvm-objdump"; [ -x "$OD" ] || OD=$(command -v llvm-objdump || true)
NM="$T/llvm-vortex/bin/llvm-nm"
echo "CLANG=$CLANG"; echo "OD=$OD"
for O in O2 O3; do
  "$CLANG" --target=riscv32-unknown-elf -march=rv32imaf -mabi=ilp32f -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs -std=c++17 -Wno-unused "-$O" -c tu.cpp -o tu_$O.o > cc-$O.log 2>&1
  echo "CC_${O}_RC=$?"; tail -3 cc-$O.log
  [ -f tu_$O.o ] || continue
  "$OD" -d --no-show-raw-insn tu_$O.o > tu_$O.s 2>&1
  awk '/^[0-9a-f]+ <[^>]*attn_d[^>]*>:/{f=1} f{print} f&&/^$/{exit}' tu_$O.s > attn_$O.s
  echo "attn_${O}_insns=$(grep -cE '^[[:space:]]+[0-9a-f]+:' attn_$O.s)"
  echo "attn_${O}_calls_scale=$(grep -cE 'jal.*<.*course_gpu_int32_scale_to_q5_11' attn_$O.s)"
  echo "attn_${O}_calls_exp=$(grep -cE 'jal.*<.*course_gpu_exp_neg_q15' attn_$O.s)"
  echo "attn_${O}_calls_rne=$(grep -cE 'jal.*<.*rne_div' attn_$O.s)"
done
echo "--- O2 中打分调用点 ---"
grep -nE 'jal.*<.*course_gpu_int32_scale_to_q5_11' attn_O2.s
echo "--- O2 中条件分支（前 30）---"
grep -nE 'b(n?e|eq|lt|ge|ltu|geu|nez)[[:space:]]' attn_O2.s | head -30
echo "--- O2 前 30 条指令 ---"
head -32 attn_O2.s
echo "--- 符号大小 ---"
"$NM" -S --defined-only tu_O2.o 2>/dev/null | grep -E 'attn_d|scale_to_q5_11|rne_div|exp_neg|bf16' || true
cp tu.cpp "$EVD/A/disasm-tu.cpp"; cp tu_O2.s "$EVD/A/disasm-tu_O2.s"; cp attn_O2.s "$EVD/A/disasm-attn_O2.s"
echo "DISASM_DONE $(date -Is)"
