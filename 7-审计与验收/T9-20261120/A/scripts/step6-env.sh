#!/bin/bash
set -u
date -Is
S="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources"
echo "=== session.c wc ==="
wc -l "$S/integration/litex/native_nano_bios/student_mini_native_session.c"
echo "=== session.c grep main/print/image ==="
grep -n "int main\|printf\|STUDENT_NATIVE\|mini_native_generate\|image\|volatile" "$S/integration/litex/native_nano_bios/student_mini_native_session.c" | head -40
echo "=== include dir ==="
ls "$S/software/include" | head
echo "=== compile with correct -I ==="
cd ~/t9/src
for f in parent.c candidate.c; do
  riscv64-unknown-elf-gcc -march=rv32im -mabi=ilp32 -ffp-contract=off -fno-fast-math -std=c11 -Wall -Wextra -O2 -c -I"$S/software" "$f" -o "/tmp/\$f.o" && echo "OK \$f"
done
