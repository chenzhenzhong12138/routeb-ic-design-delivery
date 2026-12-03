#!/bin/bash
set -u
for t in B-parent-q00 B-cand-q00; do
  echo "=== $t ==="
  cat ~/t9/logs/$t.launch 2>&1 | sed 's/^/  /'
  grep -E "STUDENT_NATIVE_CPU " ~/t9/out/$t/console.log 2>/dev/null | head -2
  grep -c STUDENT_NATIVE_TOKEN ~/t9/out/$t/console.log 2>/dev/null || true
  sha256sum ~/t9/out/$t/work/soc/software/bios/bios.bin 2>/dev/null
done
echo "=== metrics ==="
python3 "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A/scripts/extract_metrics.py" ~/t9/out/B-parent-q00/console.log ~/t9/out/B-cand-q00/console.log 2>&1 | tail -50
