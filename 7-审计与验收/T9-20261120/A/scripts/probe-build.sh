#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
S="$R/student-mini-v1-cpu-gpu/sources"
echo "=== bios Makefile ==="
cat "$S/integration/litex/native_nano_bios/Makefile"
echo "=== VexRiscv profile ==="
ls -l "$S/build/vexriscv-profiles/" 2>&1 | head
echo "=== libc cache ==="
ls -d "$R/8-本轮实验"/nano-baseline-*/soc/software/libc 2>&1 | head -3
echo "=== checkpoint ==="
ls -d "$R/8-本轮实验/历史原始证据归档/native-nano"/*/ 2>&1 | head -3
echo "=== runtime imports ==="
ls "$S/shared/python/soc_ai_labs/" 2>&1 | head -20
grep -n "^import\|^from" "$S/shared/python/soc_ai_labs/student_mini_nano_runtime.py" 2>&1 | head -12
echo "=== soc.build_soc signature ==="
grep -n "def build_soc" -A 12 "$S/integration/litex/soc.py" | head -30
