#!/bin/bash
set -u
T=/home/czz/t11s9gpu-20261125T195013Z/tools
EXZ="/mnt/d/RouteB-work/T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne"
S9SRC=/mnt/d/RouteB-work/T11-S9-GPU-20261125T195013Z-t11-s9-gpu/gpu/src/port1_q02.cu
OUT="$EXZ/disasm"; mkdir -p "$OUT"; cd "$OUT" || exit 3
sed -n '12,181p' "$S9SRC" > helpers_raw.inc
wc -l helpers_raw.inc
cat > tu.cpp <<'EOF'
#include <stdint.h>
#include "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/software/include/numeric_luts.h"
#define __host__
#define __device__
#include "helpers_raw.inc"
void *s11_keep[] = {(void *)&gpu_signed_magnitude_i64, (void *)&gpu_round_even_u64,
                    (void *)&gpu_round_q11_to_q6, (void *)&course_gpu_int32_scale_to_q5_11,
                    (void *)&course_gpu_q22_requantize_int8};
EOF
CLANG=""
for c in "$T/llvm-vortex/bin/clang-20" "$T/llvm-vortex/bin/clang" "$T/shim/llvm/bin/clang"; do
  [ -x "$c" ] && { CLANG="$c"; break; }
done
GCC="$T/riscv32-gnu-toolchain/bin/riscv32-unknown-elf-gcc"
echo "CLANG=$CLANG"; echo "GCC=$GCC"
NM="$T/llvm-vortex/bin/llvm-nm"; [ -x "$NM" ] || NM="$T/riscv32-gnu-toolchain/bin/riscv32-unknown-elf-nm"
OD="$T/llvm-vortex/bin/llvm-objdump"; [ -x "$OD" ] || OD="$T/riscv32-gnu-toolchain/bin/riscv32-unknown-elf-objdump"
echo "NM=$NM"; echo "OD=$OD"
BASEFLAGS="-march=rv32imaf -mabi=ilp32f -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs"
if [ -n "$CLANG" ]; then
  "$CLANG" --target=riscv32-unknown-elf $BASEFLAGS -O3 -std=c++17 -Wno-unused -c tu.cpp -o tu_o3.o > cc-o3.log 2>&1; echo "CC_O3_RC=$?"
  "$CLANG" --target=riscv32-unknown-elf $BASEFLAGS -O2 -std=c++17 -Wno-unused -c tu.cpp -o tu_o2.o > cc-o2.log 2>&1; echo "CC_O2_RC=$?"
else
  "$GCC" $BASEFLAGS -O3 -std=c++17 -w -c tu.cpp -o tu_o3.o > cc-o3.log 2>&1; echo "CC_O3_RC=$?"
  "$GCC" $BASEFLAGS -O2 -std=c++17 -w -c tu.cpp -o tu_o2.o > cc-o2.log 2>&1; echo "CC_O2_RC=$?"
fi
cat cc-o3.log; ls -l tu_o3.o tu_o2.o 2>/dev/null
echo "--- undefined symbols O3 (= libgcc 64 位除法检查) ---"
"$NM" -u tu_o3.o 2>&1 | sort
echo "--- undefined symbols O2 ---"
"$NM" -u tu_o2.o 2>&1 | sort
echo "--- defined symbols O3 (size) ---"
"$NM" --defined-only -S tu_o3.o 2>&1 | sort
"$OD" -d --no-show-raw-insn tu_o3.o > tu_o3.s 2>&1
"$OD" -d --no-show-raw-insn tu_o2.o > tu_o2.s 2>&1
wc -l tu_o3.s tu_o2.s
for fn in gpu_round_even_u64 gpu_signed_magnitude_i64 course_gpu_q22_requantize_int8; do
  echo "===== FUNCTION $fn @O3 ====="
  awk -v F="$fn" '$0 ~ ("<"F">:") {f=1} f {print} f && /^$/ {exit}' tu_o3.s | head -100
  echo "===== INSN COUNT $fn @O3 ====="
  awk -v F="$fn" '$0 ~ ("<"F">:") {f=1;next} f && /^$/ {exit} f {print}' tu_o3.s | grep -cE '^\s+[0-9a-f]+:' || true
done
echo DISASM_DONE $(date -Is)
