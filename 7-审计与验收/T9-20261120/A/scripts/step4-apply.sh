#!/bin/bash
set -eu
cd ~/t9/src
python3 - <<'PY'
from pathlib import Path
p=Path('parent.c'); t=p.read_text()

old_mm = """static void matmul(const mini_native_model *m, unsigned id, const float *x,
                   unsigned in, unsigned out, unsigned transpose, float *y) {"""
assert t.count(old_mm)==1

new_mm = """static void matmul_q(const mini_native_model *m, unsigned id, const int8_t *a, float as,
                     unsigned in, unsigned out, unsigned transpose, float *y) {
    float s=as*m->scale[id];
    const int8_t *w=m->weight[id];
    unsigned stride=transpose ? 1 : out;
    for(unsigned j=0;j<out;++j) {
        int32_t acc=0;
        if(in) {
            const int8_t *p=w+(transpose ? j*in : j);
            unsigned k=0;
            for(;;) {
                acc+=(int32_t)a[k]*(*p);
                ++k;
                if(k==in) break;
                p+=stride;
            }
        }
        y[j]=rounded((float)acc*s);
    }
}

static void matmul(const mini_native_model *m, unsigned id, const float *x,
                   unsigned in, unsigned out, unsigned transpose, float *y) {"""
t=t.replace(old_mm,new_mm)

old_step = """            norm(m,MINI_ATTN_NORM,hidden[row],normalized[row]);
            matmul(m,MINI_CKV,normalized[row],16,8,0,cache[start+row]);
            matmul(m,MINI_KPE,normalized[row],16,4,0,cache[start+row]+8);
            rope(cache[start+row]+8,start+row);
            matmul(m,MINI_INDEX_K,normalized[row],16,8,0,index_cache[start+row]);
            matmul(m,MINI_Q_NOPE,normalized[row],16,8,0,queries[row]);
            matmul(m,MINI_Q_PE,normalized[row],16,4,0,queries[row]+8);
            rope(queries[row]+8,start+row);
            matmul(m,MINI_INDEX_Q,normalized[row],16,8,0,index_queries[row]);
"""
assert t.count(old_step)==1
new_step = """            norm(m,MINI_ATTN_NORM,hidden[row],normalized[row]);
            int8_t actq[16]; float acts=quantize(normalized[row],16,actq);
            matmul_q(m,MINI_CKV,actq,acts,16,8,0,cache[start+row]);
            matmul_q(m,MINI_KPE,actq,acts,16,4,0,cache[start+row]+8);
            rope(cache[start+row]+8,start+row);
            matmul_q(m,MINI_INDEX_K,actq,acts,16,8,0,index_cache[start+row]);
            matmul_q(m,MINI_Q_NOPE,actq,acts,16,8,0,queries[row]);
            matmul_q(m,MINI_Q_PE,actq,acts,16,4,0,queries[row]+8);
            rope(queries[row]+8,start+row);
            matmul_q(m,MINI_INDEX_Q,actq,acts,16,8,0,index_queries[row]);
"""
t=t.replace(old_step,new_step)
Path('candidate.c').write_text(t)
print('parent bytes',len(p.read_text()),'candidate bytes',len(t))
print('matmul( calls left:',t.count('matmul(m,'))
print('matmul_q( calls:',t.count('matmul_q(m,'))
PY
echo "=== sha ==="
sha256sum parent.c candidate.c
echo "=== diff -u ==="
diff -u parent.c candidate.c > ~/t9/out/A-diff.patch; cat ~/t9/out/A-diff.patch
echo "=== syntax check (riscv) ==="
S="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources"
riscv64-unknown-elf-gcc -march=rv32im -mabi=ilp32 -ffp-contract=off -fno-fast-math -std=c11 -Wall -Wextra -fsyntax-only -I"$S/software/include" candidate.c 2>&1 | head -30
echo "riscv syntax rc=$?"
