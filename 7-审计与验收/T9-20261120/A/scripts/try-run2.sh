#!/bin/bash
set -u
O=~/t9/out/A-parent-q00
G=$O/work/soc/gateware
echo "=== .so locations ==="
find $G -name '*.so' | head -10
D=$G/obj_dir
find $G -name '*.so' -exec cp -n {} $D/ \;
ls -1 $D/*.so 2>&1 | head -6
echo "=== run Vsim in obj_dir ==="
cd $D
timeout -s TERM 600 ./Vsim 2>&1 | tail -12
echo "rc=$?"
