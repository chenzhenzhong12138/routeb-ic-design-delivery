#!/bin/bash
set -u
cd ~/t8 || exit 1
for q in 01 02 04 05 07 08 09 10 11; do
  echo "start $q $(date -Is)" >> ~/t8/logs/C-batch.txt
  python3 run_question.py --qidx "$q" --out ~/t8/out/C-q"$q" --timeout 1800 >> ~/t8/logs/C-batch.txt 2>&1
  echo "rc=$? $q $(date -Is)" >> ~/t8/logs/C-batch.txt
done
echo "BATCH_DONE $(date -Is)" >> ~/t8/logs/C-batch.txt
