#!/bin/bash
set -u
echo "=== parent build.log (tail 30) ==="
tail -30 ~/t9/out/A-parent-q00/work/build.log 2>&1
echo "=== bytes ==="; wc -c ~/t9/out/A-parent-q00/work/build.log 2>&1
