#!/bin/bash
set -u
cd ~/t9/src
echo "=== quantize/matmul/step region ==="
grep -n "quantize\|static void matmul\|static void norm\|rounded\|MINI_CKV\|MINI_Q_NOPE" parent.c | head -40
echo "--- matmul body ---"
awk '/static void matmul\(/,/^}/' parent.c
echo "--- quantize body ---"
awk '/^static float quantize\(/,/^}/' parent.c
echo "--- rounded ---"
awk '/static .*rounded\(/,/^}/' parent.c
echo "--- step loop ---"
grep -n "for(unsigned row=0" parent.c
