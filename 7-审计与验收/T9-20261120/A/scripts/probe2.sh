#!/bin/bash
set -u
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
S="$R/student-mini-v1-cpu-gpu/sources"
echo "=== sources size (excl build,.venv) ==="
du -sh --exclude=build --exclude=.venv "$S" 2>/dev/null
echo "=== venv module ==="
python3 -m venv -h >/dev/null 2>&1 && echo "venv OK" || echo "venv MISSING"
echo "=== pip ==="
python3 -m pip --version 2>&1 | head -2
