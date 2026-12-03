#!/usr/bin/env python3
"""bios.bin -> sim_rom.init : 每行 8 位小写 hex，小端字序。"""
import sys, hashlib
src, dst = sys.argv[1], sys.argv[2]
data = open(src,'rb').read()
assert len(data) % 4 == 0, len(data)
words = [int.from_bytes(data[i:i+4],'little') for i in range(0,len(data),4)]
with open(dst,'w',newline='\n') as f:
    for w in words: f.write('%08x\n' % w)
print('words=%d bytes=%d sha256=%s' % (len(words), len(data), hashlib.sha256(open(dst,'rb').read()).hexdigest()))
