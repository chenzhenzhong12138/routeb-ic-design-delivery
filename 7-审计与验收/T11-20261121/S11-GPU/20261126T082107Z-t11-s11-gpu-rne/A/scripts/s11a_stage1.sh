#!/bin/bash
set -u
EXZ="/mnt/d/RouteB-work/T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne"
EVD="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S11-GPU/20261126T082107Z-t11-s11-gpu-rne"
mkdir -p "$EXZ/logs"
bash "$EXZ/scripts/s11a_env.sh" 2>&1 | tee "$EXZ/logs/env.txt"
echo
bash "$EXZ/scripts/s11a_diag.sh" 2>&1 | tee "$EXZ/logs/diag.txt"
echo
cd "$EXZ/hostdiff" || exit 3
gcc -O2 -std=gnu11 -Wall -Wextra -o s11a_hostdiff s11a_hostdiff.c > build-gcc.txt 2>&1
echo "GCC_RC=$?"
cat build-gcc.txt
ls -l s11a_hostdiff 2>/dev/null && sha256sum s11a_hostdiff
echo "--- run ---"
/usr/bin/time -f "HOSTDIFF_HOST_SECONDS=%e" ./s11a_hostdiff > run.txt 2> run-time.txt
echo "RUN_RC=$?"
cat run-time.txt
head -30 run.txt
echo "..."
tail -6 run.txt
mkdir -p "$EVD/A/host-diff"
cp s11a_hostdiff.c build-gcc.txt run.txt run-time.txt "$EVD/A/host-diff/" 2>/dev/null
gcc --version | head -1 > "$EVD/A/host-diff/gcc-version.txt"
echo "--- evidence shas ---"
sha256sum "$EVD/A/host-diff/"* 2>/dev/null
echo STAGE1_DONE $(date -Is)
