#!/bin/bash
set -u
grep -n "ImportError\|No module named\|Error\|error:" ~/t9/out/A-parent-q00/work/build.log | tail -12
echo "--- tail 12 ---"
tail -12 ~/t9/out/A-parent-q00/work/build.log
