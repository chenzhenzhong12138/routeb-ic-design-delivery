#!/bin/bash
set -u
G=~/t9/out/A-parent-q00/work/soc/gateware
ls "$G" 2>&1 | head -10
echo "=== grep verilator errors in build.log ==="
grep -nE "%Error|Error:|error:|command not found|verilator" ~/t9/out/A-parent-q00/work/build.log | tail -15
echo "=== tail 20 build.log ==="
tail -20 ~/t9/out/A-parent-q00/work/build.log
