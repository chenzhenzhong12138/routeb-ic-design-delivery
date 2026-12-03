#!/bin/bash
set -u
Q="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/Nano冻结问题GPU目标-20261108/00/image"
python3 - <<PY
import struct
b=open("$Q/image.bin","rb").read()
print("bytes",len(b))
vals=struct.unpack_from("<19f",b,13824)
print(["%.6g"%v for v in vals])
print("prompt",struct.unpack_from("<6I",b,15424))
print("first weight bytes",b[0:8].hex())
PY
