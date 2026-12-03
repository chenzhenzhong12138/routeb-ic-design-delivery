import sys
N=int(sys.argv[1]); P=sys.argv[2]; out=sys.argv[3]
src=open(P,encoding='utf-8').read()
anchor="    if(!m || !prompt || !result || !prompt_count || prompt_count+12>32) return -1;"
assert src.count(anchor)==1
block='/* PAD 臂 · 永不被执行的等长填充（落位噪声地板用）。pad_flag 为 volatile、初值 0，运行期恒不进入；\n   块内只有 NOP，不改任何数值路径。填充规模按候选 .text 调，做到 4 B 粒度。 */\nstatic volatile int pad_flag = 0;\n'
ins='    if(__builtin_expect(pad_flag, 0)) { __asm__ __volatile__(".rept %d\\n nop\\n .endr\\n" ::: "memory"); }\n' % N
i=src.index('int mini_native_generate(')
src=src[:i]+block+'\n'+src[i:]
src=src.replace(anchor, ins+anchor, 1)
open(out,'w',encoding='utf-8').write(src)
print('pad N=%d' % N)
