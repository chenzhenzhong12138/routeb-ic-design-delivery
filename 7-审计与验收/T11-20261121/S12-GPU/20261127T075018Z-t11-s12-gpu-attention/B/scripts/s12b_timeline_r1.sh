#!/bin/bash
# S12G-B R1 串行时间线 + 真实 stats 留档核对（single-instance 证据）
set -u
B="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S12-GPU/20261127T075018Z-t11-s12-gpu-attention/B"
O="$B/raw/serial-timeline-r1.txt"
{
  echo "# S12G-B R1 8 次重跑串行时间线（runs-r1，launch.txt 原文摘取）"
  echo "# lock: $(cat /mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention/logs/b/gpu-lock-r1.txt)"
  echo "arm,start,end,bin_sha256,img_sha256,stats_bytes,rc"
  for t in ctrl_q02 cand_q02 ctrl_q02/rep2 cand_q02/rep2 ctrl_q06 cand_q06 ctrl_q06/rep2 cand_q06/rep2; do
    L="$B/runs-r1/$t/launch.txt"
    s=$(grep -m1 '^start=' "$L" | cut -d= -f2-)
    e=$(grep -m1 '^end=' "$L" | cut -d= -f2-)
    bs=$(grep -m1 '^bin_sha256=' "$L" | cut -d= -f2-)
    im=$(grep -m1 '^img_sha256=' "$L" | cut -d= -f2-)
    rc=$(grep -m1 '^rc=' "$L" | cut -d= -f2-)
    sb=$(stat -c %s "$B/runs-r1/$t/ramulator.stats.log" 2>/dev/null || echo NA)
    echo "$t,$s,$e,$bs,$im,$sb,$rc"
  done
  echo
  echo "# R-B1 只读不覆盖证据：每腿同时存在运行时原件与留档副本"
  for t in ctrl_q02 cand_q06; do
    echo "-- $t --"; ls -l "$B/runs-r1/$t" | grep -E 'ramulator|run.log'
  done
  echo "# 缺失占位（应为空）"; ls "$B/runs-r1"/*/ramulator-stats-missing.txt 2>/dev/null || echo "NONE"
  echo "# 全局 ps 首尾"; grep -E '^===' "$B/ps-snapshots-r1.txt"
  echo "# r0 B/runs/ 未被本轮触碰（mtime 早于 r1 起点 17:37）"; ls -l --time-style=+%Y-%m-%dT%H:%M "$B/runs/ctrl_q02" | tail -n +2 | head -3
  echo "# 体积"; find "$B" -type f | wc -l; du -sb "$B" | cut -f1
} > "$O" 2>&1
cat "$O"
