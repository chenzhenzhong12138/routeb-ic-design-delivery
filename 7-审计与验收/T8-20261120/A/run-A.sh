#!/bin/bash
set -u
mkdir -p ~/t8/out ~/t8/logs
cd ~/t8 || exit 1
python3 run_question.py --qidx 00 --out ~/t8/out/A-q0 --timeout 1800 > ~/t8/logs/A-q0.launch 2>&1
echo "q0 rc=$?" >> ~/t8/logs/A-run.txt
python3 run_question.py --qidx 03 --out ~/t8/out/A-q3 --timeout 1800 > ~/t8/logs/A-q3.launch 2>&1
echo "q3 rc=$?" >> ~/t8/logs/A-run.txt
date -Is >> ~/t8/logs/A-run.txt
