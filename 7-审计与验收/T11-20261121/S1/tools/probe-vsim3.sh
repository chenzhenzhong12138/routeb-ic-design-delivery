#!/bin/bash
set +e
WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
echo "=== Nano冻结问题CPU目标 tree ==="
find "$WS/8-本轮实验/Nano冻结问题CPU目标-20261108" -maxdepth 3 | head -40
echo "=== modules dirs ==="
find "$WS/8-本轮实验" -type d -name modules 2>/dev/null | head
echo "=== clocker.so list ==="
find "$WS" -name 'clocker.so' 2>/dev/null | head
echo "=== 可搬移 clean-runtime ==="
find "$WS/8-本轮实验/NanoCPU可搬移运行包-20261109/clean-runtime" -maxdepth 2 | head -40
