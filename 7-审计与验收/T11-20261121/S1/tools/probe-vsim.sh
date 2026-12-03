#!/bin/bash
set +e
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
B="$WS/8-本轮实验/nano-fixedrom-baseline-1794284177187099883"
echo "=== Vsim file type ==="
file "$B/soc/gateware/obj_dir/Vsim" 2>&1
echo "=== ldd ==="
ldd "$B/soc/gateware/obj_dir/Vsim" 2>&1 | head -20
echo "=== obj_dir contents ==="
ls "$B/soc/gateware/obj_dir" 2>&1 | head
echo "=== run attempt ==="
rm -rf /tmp/vsimprobe; mkdir -p /tmp/vsimprobe
cp "$B/soc/gateware/"*.init /tmp/vsimprobe/ 2>&1
cp "$B/soc/gateware/"sim_config.js "$B/soc/gateware/"sim_header.h "$B/soc/gateware/"sim_init.cpp /tmp/vsimprobe/ 2>/dev/null
cp "$B/soc/gateware/obj_dir/Vsim" /tmp/vsimprobe/ 2>&1
ls -la /tmp/vsimprobe
cd /tmp/vsimprobe && timeout 20 ./Vsim --help 2>&1 | head -30
echo "exit=$?"
echo "=== try no args, feed EOF ==="
cd /tmp/vsimprobe && echo "" | timeout 25 ./Vsim 2>&1 | head -40
echo "exit2=$?"
echo "=== files after ==="
ls -la /tmp/vsimprobe
