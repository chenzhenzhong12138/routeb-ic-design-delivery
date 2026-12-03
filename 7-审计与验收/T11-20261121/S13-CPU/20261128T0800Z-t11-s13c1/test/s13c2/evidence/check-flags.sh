#!/bin/bash
W=/mnt/d/RouteB-work/T11-S13-CPU-20261128T0800Z/ablation/build/M0/software/bios
cd "$W" || exit 9
make -n -B bios.elf > /tmp/maken.txt 2>/dev/null
echo "maken lines: $(wc -l < /tmp/maken.txt)"
echo "=== gcc invocations (first 2) ==="
grep -n 'gcc' /tmp/maken.txt | head -2 | cut -c1-600
echo "=== flags used for nano.c object ==="
grep -o 'riscv64[^ ]*gcc[^&]*nano\.c' /tmp/maken.txt | head -1 | tr ' ' '\n' | grep -E '^-' 
echo "=== CFLAGS source ==="
grep -rn 'CFLAGS *[:+?]*=' ../include/generated/variables.mak ../../include/generated/*.mak 2>/dev/null | head -5
grep -rn '^CFLAGS' /workspace 2>/dev/null | head -2
echo "=== which makefile defines -O ==="
grep -rn 'CFLAGS' ../include/generated/variables.mak 2>/dev/null | head
ls ../include/generated/ | head
