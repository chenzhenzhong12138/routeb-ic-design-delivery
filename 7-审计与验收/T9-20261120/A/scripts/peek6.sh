#!/bin/bash
set -u
echo "=== modules.c 40-70 ==="
sed -n '40,70p' ~/t9/venv/lib/python3.12/site-packages/litex/build/sim/core/modules.c
echo "=== candidate module list files ==="
ls ~/t9/out/A-parent-q00/work/soc/gateware/obj_dir/*.list ~/t9/out/A-parent-q00/work/soc/gateware/*.list 2>&1 | head
grep -rn "modules.load\|modules_list\|load(" ~/t9/out/A-parent-q00/work/soc/gateware/obj_dir/sim_init.c 2>/dev/null | head -5
