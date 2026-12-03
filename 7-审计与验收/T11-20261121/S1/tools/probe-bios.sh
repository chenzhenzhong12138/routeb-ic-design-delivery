#!/bin/bash
set +e
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
B="$WS/8-本轮实验/nano-fixedrom-baseline-1794284177187099883"
echo "=== soc/software tree ==="
find "$B/soc/software" -maxdepth 2 | head -40
echo "=== bios dir ==="
ls -la "$B/soc/software/bios"
echo "=== sim_rom.init head ==="
head -c 200 "$B/soc/gateware/sim_rom.init" | od -c | head -5
echo "=== sizes ==="
stat -c '%s %n' "$B/soc/gateware/sim_rom.init" "$B/soc/software/bios/bios.bin" "$B/image/image.bin" "$B/loader.bin"
echo "=== modules list ==="
ls "$WS/8-本轮实验/NanoCPU可搬移运行包-20261109/clean-runtime/00/modules"
echo "=== apt picolibc ==="
apt-cache policy picolibc-riscv64-unknown-elf 2>&1 | head -5
