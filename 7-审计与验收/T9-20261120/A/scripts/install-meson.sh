#!/bin/bash
set -u
A="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A"
~/t9/venv/bin/python -m pip install --quiet meson ninja 2>&1 | tail -2
cp "$A/scripts/run_t9_target.py" ~/t9/tree/scripts/run_t9_target.py
~/t9/venv/bin/python -c "import mesonbuild" 2>&1 | tail -1
~/t9/venv/bin/meson --version
which ninja || ~/t9/venv/bin/ninja --version
echo READY
