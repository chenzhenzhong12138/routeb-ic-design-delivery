#!/bin/bash
set +e
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
S="$WS/student-mini-v1-cpu-gpu/sources"
echo "=== native_nano_bios/Makefile ==="
cat "$S/integration/litex/native_nano_bios/Makefile"
echo "=== frozen 12 questions dir ==="
D="$WS/8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703"
ls "$D" | head -20
echo "=== find questions ==="
grep -rl '一加一' "$D" 2>/dev/null | head -5
echo "=== FROZEN questions json? ==="
find "$WS/8-本轮实验" -maxdepth 2 -name '*frozen*' -o -maxdepth 2 -name '*12*' 2>/dev/null | head -10
