#!/bin/bash
set -u
cd ~/t8 || exit 1
/usr/bin/time -v python3 run_question.py --qidx 06 --out ~/t8/out/C-q6 --timeout 1800 > ~/t8/logs/C-q6.launch 2> ~/t8/logs/C-q6.time
echo "q6 rc=$?" >> ~/t8/logs/C-run.txt
