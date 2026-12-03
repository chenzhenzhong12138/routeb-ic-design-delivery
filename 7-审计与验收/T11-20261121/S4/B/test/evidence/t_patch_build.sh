#!/bin/bash
set -u
W=/mnt/d/RouteB-work/T11-20261121-S4
cd $W/tester
cp $W/src/V5_nano.c src/V5_nano.c
cp $W/tester/0001.patch 0001.patch
patch -p1 < 0001.patch
cp src/V5_nano.c src/V6_nano.c
echo "--- cmp with built V6 ---"
if cmp -s src/V6_nano.c $W/src/V6_nano.c; then echo IDENTICAL_TO_BUILT_V6; else echo DIFFER; diff -u $W/src/V6_nano.c src/V6_nano.c | head -40; fi
sha256sum src/V6_nano.c
echo "--- build TB0 ---"
cd $W && python3 tools/s4a_build.py --root $W --src tester/src/V6_nano.c --bid TB0
