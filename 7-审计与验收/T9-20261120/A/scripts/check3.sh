#!/bin/bash
set -u
sed -n '50,62p' ~/t9/venv/lib/python3.12/site-packages/litex/soc/software/bios/Makefile
echo "--- PYTHON in variables.mak ---"
grep -rn "PYTHON" ~/t9/out/A-parent-q00/work/soc/software/include/generated/variables.mak 2>/dev/null | head -3
grep -rn "^PYTHON" ~/t9/venv/lib/python3.12/site-packages/litex/soc/software/*.mak 2>/dev/null | head -5
