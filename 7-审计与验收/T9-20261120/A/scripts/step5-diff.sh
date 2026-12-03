#!/bin/bash
set -u
cd ~/t9/src
diff -u parent.c candidate.c > ~/t9/out/A-diff.patch
echo "diff rc=$?"
cat ~/t9/out/A-diff.patch
echo "=== all matmul call sites (candidate) ==="
grep -n "matmul" candidate.c
echo "=== syntax check riscv ==="
S="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources"
riscv64-unknown-elf-gcc -march=rv32im -mabi=ilp32 -ffp-contract=off -fno-fast-math -std=c11 -Wall -Wextra -fsyntax-only -I"$S/software/include" candidate.c
echo "riscv rc=$?"
riscv64-unknown-elf-gcc -march=rv32im -mabi=ilp32 -ffp-contract=off -fno-fast-math -std=c11 -Wall -Wextra -fsyntax-only -I"$S/software/include" parent.c
echo "parent riscv rc=$?"
echo "=== headers used ==="
head -12 candidate.c
