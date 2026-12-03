#!/bin/bash
set -u
cd ~/t9/src
sed -n '176,200p' parent.c | cat -A | sed 's/\$$//' | head -0
echo "--- 176..200 plain ---"
awk 'NR>=176 && NR<=200 {printf "%d: %s\n", NR, $0}' parent.c
echo "--- 40..70 ---"
awk 'NR>=40 && NR<=70 {printf "%d: %s\n", NR, $0}' parent.c
