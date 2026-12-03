#!/usr/bin/env bash
set -u
PKG='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/M0-certification/20261124T143319Z-t11-m0-certify/B/M0-candidate'
RUN='/mnt/d/RouteB-work/T11-M0-certification-20261124T143319Z-t11-m0-certify/tester-q09'
echo "PRECHECK_RUN_EXISTS=$( [ -e "$RUN" ] && echo YES || echo NO )"
echo "HOSTDATE=$(date -Is)"
mkdir -p "$RUN/rom/A0" "$RUN/rom/M0"
cd "$PKG" || exit 9
echo "== STEP1 sha256sum =="
sha256sum bin/Vsim bin/M0/bios.bin bin/A0/bios.bin bin/C0/bios.bin source/M0_combined_nano.c source/A0_V5_nano.c source/C0_baseline_combo_nano.c | tee "$RUN/step1_sha.txt"
echo "VSIM_BYTES=$(stat -c %s bin/Vsim)"
echo "== STEP2 rom12 A0 =="
python3 tools/rom12.py --root "$PKG" --bid A0 --questions 09 --out "$RUN/rom/A0" 2>&1 | tee "$RUN/step2_rom_A0.txt"
echo "ROMDIR_A0:"; ls -l "$RUN/rom/A0"
echo "== STEP2 rom12 M0 =="
python3 tools/rom12.py --root "$PKG" --bid M0 --questions 09 --out "$RUN/rom/M0" 2>&1 | tee "$RUN/step2_rom_M0.txt"
echo "ROMDIR_M0:"; ls -l "$RUN/rom/M0"
echo "== pgrep before all =="; pgrep -x -c Vsim
echo "== STEP3 run A0 =="
python3 tools/run1.py --root "$PKG" --bid A0 --q 09 --out "$RUN/runs/A0/q09" --rom "$RUN/rom/A0/q09.init" --cap 180 2>&1 | tee "$RUN/step3_run_A0.txt"
echo "== pgrep mid =="; pgrep -x -c Vsim
echo "== STEP3 run M0 (under strace if available) =="
if command -v strace >/dev/null 2>&1; then
  strace -f -e trace=openat,execve -o "$RUN/trace_M0.txt" python3 tools/run1.py --root "$PKG" --bid M0 --q 09 --out "$RUN/runs/M0/q09" --rom "$RUN/rom/M0/q09.init" --cap 180 2>&1 | tee "$RUN/step3_run_M0.txt"
  echo "STRACE=yes"
else
  python3 tools/run1.py --root "$PKG" --bid M0 --q 09 --out "$RUN/runs/M0/q09" --rom "$RUN/rom/M0/q09.init" --cap 180 2>&1 | tee "$RUN/step3_run_M0.txt"
  echo "STRACE=no"
fi
echo "== pgrep after all =="; pgrep -x -c Vsim
echo "== SUMMARY =="
python3 - "$RUN" <<'PY'
import json,sys,os
R=sys.argv[1]
for bid in ('A0','M0'):
    p=os.path.join(R,'runs',bid,'q09')
    j=json.load(open(os.path.join(p,'run.json')))
    print(bid, 'digest=',j['digest'])
    print(bid, 'cycles=',(j.get('cpu') or {}).get('cycles'),'instr=',(j.get('cpu') or {}).get('instructions'),
          'ibus=',(j.get('cpu') or {}).get('ibus_bytes'),'dbus=',(j.get('cpu') or {}).get('dbus_bytes'),
          'status=',(j.get('cpu') or {}).get('status'))
    print(bid, 'tokens=',j.get('tokens'),'n_token=',j.get('n_token'),'hidden=',j.get('n_hidden'),'logits=',j.get('n_logits'),
          'complete=',j.get('complete'),'timeout=',j.get('timeout'),'pid=',j.get('pid'),
          'pgrep_before=',j.get('pgrep_before'),'pgrep_after=',j.get('pgrep_after'),'wall=',j.get('wall_s'))
    print(bid,'complete_line=',j.get('complete_line'))
    print(bid,'vsim.pid file=',open(os.path.join(p,'vsim.pid')).read().strip(),'pgrep_before.txt=',open(os.path.join(p,'pgrep_before.txt')).read().strip(),'pgrep_after.txt=',open(os.path.join(p,'pgrep_after.txt')).read().strip())
PY
echo "== DONE =="
