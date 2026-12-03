#!/bin/bash
set -u
cd ~/t9/src
awk 'NR>=120 && NR<=182 {printf "%d: %s\n", NR, $0}' parent.c
