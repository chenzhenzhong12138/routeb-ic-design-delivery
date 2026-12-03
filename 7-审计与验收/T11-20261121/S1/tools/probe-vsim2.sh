#!/bin/bash
set +e
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
B="$WS/8-本轮实验/nano-fixedrom-baseline-1794284177187099883"
echo "=== strings candidates ==="
strings -a /tmp/vsimprobe/Vsim | grep -nE '\.(so|json|js|init|dtb|py)$' | sort -u | head -40
echo "=== modules.c line hint ==="
strings -a /tmp/vsimprobe/Vsim | grep -i 'modules.c' | head -5
echo "=== strace? ==="
which strace ltrace
echo "=== other obj_dirs ==="
for d in "$WS"/8-本轮实验/nano-fixedrom-*/soc/gateware/obj_dir; do echo "-- $d"; ls -a "$d" | head; done 2>&1 | head -40
echo "=== any .so in experiment trees ==="
find "$WS/8-本轮实验" -maxdepth 4 -name '*.so' 2>/dev/null | head -20
echo "=== 可搬移运行包 ==="
ls "$WS/8-本轮实验/NanoCPU可搬移运行包-20261109" 2>&1 | head -20
