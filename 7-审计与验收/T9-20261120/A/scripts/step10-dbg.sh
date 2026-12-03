#!/bin/bash
set -u
Q="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108/00/image"
grep -nE "SCALES_FP32_OFFSET|SCALE_.*_INDEX|PROMPT_TOKENS_U32|GENERATED_TOKENS|OPERATOR_SCRATCH|SIZE_BYTES|IMAGE_BYTES|_END_OFFSET" "$Q/student_mini_native_image.h" | head -40
echo "=== manifest size ==="
python3 -c "import json;m=json.load(open('$Q/manifest.json'));print(m['size_bytes'], m['prompt_tokens'], m.get('scale_index'), m.get('scale_order'))"
echo "=== tail of header ==="
tail -30 "$Q/student_mini_native_image.h"
