#!/bin/bash
set -u
A="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T9-20261120/A"
H=~/t9/out/host
G="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题双端验收-20261108"
mkdir -p "$A/diff" "$A/src" "$A/runs" "$A/compare" "$A/scripts"
cp ~/t9/src/parent.c ~/t9/src/candidate.c "$A/src/"
cp ~/t9/out/A-diff.patch "$A/diff/A-parent-to-candidate.patch"
for q in 00 09; do
  cp $H/parent-q$q.txt $H/candidate-q$q.txt $H/parent-q$q.build.err $H/candidate-q$q.build.err "$A/runs/" 2>/dev/null
  python3 "$A/scripts/compare_transcripts.py" $H/parent-q$q.txt $H/candidate-q$q.txt > "$A/compare/parent-vs-candidate-q$q.json"
  python3 "$A/scripts/compare_transcripts.py" "$G/$q/cpu-console.log" $H/parent-q$q.txt > "$A/compare/golden-target-vs-host-parent-q$q.json"
  echo "q$q cmp done"
done
echo "=== env blocker re-check (verbatim) ==="
ls -l "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/.venv/bin/python" 2>&1
python3 -c "import litex" 2>&1 | tail -1
ls "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/locked-verilator-5.040/bin" 2>&1
verilator --version 2>&1
ls /mnt/e 2>&1
echo "=== parent source untouched? ==="
sha256sum "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/software/student_mini_native_nano.c"
sha256sum "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/nano-fixedrom-final-stride_rne15-1794285560216420872/student_mini_native_nano.c"
