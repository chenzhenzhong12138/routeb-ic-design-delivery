#!/bin/bash
set +e
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
P="$WS/8-本轮实验/NanoCPU可搬移运行包-20261109"
echo "=== top ==="; ls -la "$P"
echo "=== package ==="; find "$P/package" -maxdepth 3 | head -40
echo "=== clean-runtime/00 ==="; find "$P/clean-runtime/00" | head -40
echo "=== clean-runtime/00/modules ==="; ls -la "$P/clean-runtime/00/modules"
echo "=== completion/验收 ==="; head -c 1200 "$P/completion.json"; echo; head -c 1500 "$P/验收封存.json"
echo "=== replay log head ==="; head -20 "$P/replay-00.log"
echo "=== 独立入口检查 ==="; ls "$P/独立入口检查"; 
