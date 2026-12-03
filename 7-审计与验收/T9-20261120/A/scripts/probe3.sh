#!/bin/bash
set -u
T=~/t9/tree
echo "=== toolchain.lock.json ==="
cat "$T/integration/litex/toolchain.lock.json" 2>&1 | head -40
echo "=== guard ==="
grep -n "build dependencies are unavailable" -B 30 "$T/integration/litex/soc.py" | head -60
