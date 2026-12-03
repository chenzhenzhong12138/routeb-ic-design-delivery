#!/bin/bash
set +e
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
S="$WS/student-mini-v1-cpu-gpu/sources"
echo "=== sources top ==="; ls "$S" 2>&1 | head -20
echo "=== venv ==="; ls -d "$S/.venv" 2>&1; ls "$S/.venv/bin" 2>&1 | head -10
echo "=== native_nano_bios ==="; ls "$S/integration/litex/native_nano_bios" 2>&1
echo "=== nano c ==="; ls -la "$S/software/student_mini_native_nano.c" 2>&1
echo "=== bios software dir ==="; ls "$S/software" 2>&1 | head -30
echo "=== litex installed? ==="; "$S/.venv/bin/python" -c "import litex;print('ok')" 2>&1 | tail -2
