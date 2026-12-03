set -e
cd '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
S=7-审计与验收/T11-20261121/S1
cd $S/T-C/tools && python3 mk_instr.py
cd '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
ORIG=student-mini-v1-cpu-gpu/sources/software/student_mini_native_nano.c
diff -u "$ORIG" $S/T-C/instr/passB/student_mini_native_nano.c > $S/T-C/instr.patch || true
diff -u "$ORIG" $S/T-C/instr/passA/student_mini_native_nano.c > $S/T-C/instr-passA.patch || true
cp $S/work/runs/passB/console.log $S/T-C/gates/passB/console.log
cp $S/T-C/instr/passB/student_mini_native_nano.c $S/T-C/instr-passB.c
cp $S/T-C/instr/passB/tc_probe.h $S/T-C/tc_probe-passB.h
cp $S/T-C/instr/passA/student_mini_native_nano.c $S/T-C/instr-passA.c
cp $S/T-C/instr/passA/tc_probe.h $S/T-C/tc_probe-passA.h
wc -l $S/T-C/instr.patch $S/T-C/instr-passA.patch
n=$(grep -c STUDENT_NATIVE_PROBE_OVERLAP $S/T-C/gates/passB/console.log || true); echo "passB overlap lines: $n"
