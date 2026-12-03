#!/bin/bash
W=/mnt/d/RouteB-work/T11-S13-CPU-20261128T0800Z/ablation/build/M0/software/bios
ELF=/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S13-CPU/20261128T0800Z-t11-s13c1/pkg/bin/M0/bios.elf
cd "$W" || exit 9
echo "=== GCCLINE (nano) ==="
make -n -B bios.elf 2>/dev/null | grep -m1 'student_mini_native_nano.c' | tr ' ' '\n' | grep -E '^-' | head -40
echo "=== VARS CFLAGS ==="
grep -rn 'CFLAGS' ../include/generated/variables.mak | head -3
echo "=== ALIGN PROFILE of sealed M0 elf ==="
riscv64-unknown-elf-readelf -sW "$ELF" | awk '$4=="FUNC" && $7!="UND" {print $2}' > /tmp/faddrs.txt
python3 - <<'PY'
v=[int(l.strip(),16) for l in open('/tmp/faddrs.txt') if l.strip()]
print("funcs=",len(v),"mod8=",sorted(set(x%8 for x in v)),"mod4=",sorted(set(x%4 for x in v)))
PY
echo "=== gcc default align under -Os / -O2 ==="
for O in -Os -O2; do echo -n "$O: "; riscv64-unknown-elf-gcc -Q --help=optimizers $O 2>/dev/null | grep -E '^  -falign-functions( |=)' | tr -d '\n'; echo; done
