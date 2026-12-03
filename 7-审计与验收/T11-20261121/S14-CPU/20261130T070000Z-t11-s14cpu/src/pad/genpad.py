import sys
N=int(sys.argv[1]); out=sys.argv[2]; srcp=sys.argv[3]
src=open(srcp,encoding='utf-8').read()
anchor="    if(!m || !prompt || !result || !prompt_count || prompt_count+12>32) return -1;"
b=[]
b.append('/* PAD 臂 · 永不被执行的填充（落位噪声地板用）。')
b.append('   pad_flag 是 volatile 且初值 0，运行期从不进入；pad_never 只被动引用，')
b.append('   目的是把 .text 撑到与 CAND 等长（<=1% 且 <=64 B），不改任何数值路径。 */')
b.append('static volatile int pad_flag = 0;')
b.append('__attribute__((noinline, used)) static int pad_never(int x) {')
b.append('    int s = x;')
for i in range(N): b.append('    s += (x ^ %d);' % (1+i))
b.append('    return s;')
b.append('}')
block='\n'.join(b)+'\n'
ins='    /* PAD：永不为真的分支，只为把 pad_never 保留在 .text 里 */\n    if(__builtin_expect(pad_flag, 0)) return pad_never(0);\n'
assert src.count(anchor)==1
i=src.index('int mini_native_generate(')
src=src[:i]+block+'\n'+src[i:]
src=src.replace(anchor, ins+anchor, 1)
open(out,'w',encoding='utf-8').write(src)
print('pad N=%d bytes=%d' % (N, len(src.encode())))
