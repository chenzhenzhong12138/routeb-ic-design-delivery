#!/bin/bash
set -x
cd /mnt/d/RouteB-work/T11-20261121-S6/tc
mkdir -p out sym
python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/tc --src 'src/combo_nano.c' --bid C0
python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/tc --src 'src/V6_nano.c' --bid B0
python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/tc --src 'src/combo_nano_pad_h92_t40.c' --bid Cp
for b in C0 B0 Cp; do
  riscv64-unknown-elf-nm -n -S --defined-only build/$b/software/bios/bios.elf | awk 'NF==4 && ($3=="t"||$3=="T"){print $4","$1","$2}' > sym/$b.csv
  wc -l sym/$b.csv
done
sha256sum build/C0/software/bios/bios.bin build/B0/software/bios/bios.bin build/Cp/software/bios/bios.bin
sha256sum build/C0/sim_rom.init build/B0/sim_rom.init build/Cp/sim_rom.init
stat -c '%n %s' build/C0/software/bios/bios.bin build/B0/software/bios/bios.bin build/Cp/software/bios/bios.bin
echo BUILD_ALL_DONE
