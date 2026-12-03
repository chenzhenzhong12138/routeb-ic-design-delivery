#!/bin/bash
set +e
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
B="$WS/8-本轮实验/nano-fixedrom-baseline-1794284177187099883"
MOD="$WS/8-本轮实验/NanoCPU可搬移运行包-20261109/clean-runtime/00/modules"
R=/root/nanoprobe
rm -rf $R; mkdir -p $R
cp "$B/soc/gateware/"*.init $R/
cp "$B/soc/gateware/sim_config.js" $R/
cp "$B/soc/gateware/obj_dir/Vsim" $R/
cp -r "$MOD" $R/modules
cd $R && ls
echo "=== run (180s cap) ==="
timeout 180 ./Vsim > console.log 2>&1
echo "rc=$?"
echo "--- tail console ---"
tail -20 console.log
echo "--- markers ---"
grep -c STUDENT_NATIVE console.log
