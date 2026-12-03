import sys
mode=sys.argv[1]; N=int(sys.argv[2]); P=sys.argv[3]; out=sys.argv[4]
src=open(P,encoding='utf-8').read()
asm='__asm__(".rept %d\\n nop\\n .endr\\n");\n' % N
blob='/* PAD 变体：文件作用域的未执行填充（只有 NOP；不改数值路径、不产生任何动态指令）。\n   目的：只改变代码落位，为落位噪声取多个样本。 */\n'+asm
if mode=='top':
    lines=src.split('\n')
    idx=max(i for i,l in enumerate(lines) if l.startswith('#include'))
    lines.insert(idx+1, blob)
    src='\n'.join(lines)
else:
    i=src.index('int mini_native_generate(')
    src=src[:i]+blob+'\n'+src[i:]
open(out,'w',encoding='utf-8').write(src)
print('made mode=%s N=%d' % (mode,N))
