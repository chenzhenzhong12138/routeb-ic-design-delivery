// SPDX-License-Identifier: Apache-2.0
// Native one-layer autoregressive model. No answer/intent/position table.
// Compile without fast-math or FP contraction: binary32 boundaries are the ABI.
// PROBE3 (S14-c1 round1)：只加计时，不改任何算术。相对父版源的全部差异都是 pr_* 计时语句与末尾一次性打印。
// v3 相对 v2 的三处改动（tester 失败项 1/3/4）：补 16/17/18/19 四个真量测槽（原先把步内三块胶水塞在 seg95 余额里）、
// pr_n[97]=1 并打印 SEG slot=97、95/96 打 derived=1 明确标成余额而非量测。
#include "include/student_mini_native_nano.h"
#include "include/operator_scalar.h"
#include <string.h>
#include <stdio.h>

/* ===================== PROBE2 · 计时基础设施 =====================
 * mcycle 只取低 32 位：每次 pr_rd() 是一个 32 位快照，两快照相减按 uint32 回绕。
 * 安全条件是「单段长度 < 2^32」。实测上限：q06 整会话 7,984,561 周期，
 * 相对 4,294,967,296 有 538 倍余量，故不读 mcycleh；GENSPAN 用 32 位差累进到 uint64_t。
 * 段号分配（旧号保持原义，便于与 S13 探针逐段对照）：
 *   0 KV 全量 quantize · 1 index KV 全量 quantize · 2 queries quantize · 3 index_queries quantize
 *   4 router quantize · 5 quantize 默认槽 · 6 KV 增量 · 7 index KV 增量 · 8 actq quantize
 *   9 embed · 10 rope · 11 attention · 12 expert(2 次/行) · 13 logits 写+argmax · 14 attn_out 残差 · 15 expert 残差合成
 *   16 cache 峰值扫描 · 17 index_cache 峰值扫描 · 18 value[]=bf(attended) 转换 · 19 final_hidden 写出（v3 新增，真量测）
 *   20+id matmul_q 整函数 · 40+id matmul 列循环（不含内部 quantize）· 60+id norm 整段
 *   70..72 final_norm 的 [sum+seed / 牛顿 / 输出] · 73..75 attn_norm 同三段 · 76..78 moe_norm 同三段
 *   80+id matmul 内部 quantize · 94 generate 序言 · 95 步内残差 · 96 generate 框架残差 · 97 末尾打印 · 98 Σ步 span */
static uint32_t pr_c[100], pr_n[100];
static unsigned pr_site = 5;
static unsigned pr_hist[13];                 /* 牛顿迭代：首次按位不动点发生在第 k 步（k=0 表示 12 步内未收敛） */
static uint64_t pr_step_sum, pr_gen_span;
static uint32_t pr_pro, pr_gen_t0;
static inline uint32_t pr_rd(void){ uint32_t lo; __asm__ volatile("csrr %0, mcycle":"=r"(lo)); return lo; }

static void pr_flush(void) {
    uint64_t leaf=0;
    for(unsigned k=0;k<100;++k) {
        if(k>=60 && k<=64) continue;             /* norm 整段：与 70..78 重叠，不计入叶子 */
        if(k>=94 && k<=99) continue;             /* 元段：由 pr_flush 自己填写 */
        leaf+=pr_c[k];
    }
    if(pr_step_sum>=leaf) pr_c[95]=(uint32_t)(pr_step_sum-leaf);
    { uint64_t frame=pr_gen_span-pr_pro; if(frame>=pr_step_sum) pr_c[96]=(uint32_t)(frame-pr_step_sum); }
    pr_c[94]=pr_pro; pr_c[98]=(uint32_t)pr_step_sum;
    pr_n[94]=pr_n[95]=pr_n[96]=pr_n[98]=1;
    for(unsigned k=0;k<100;++k) {
        if(!pr_n[k]) continue;
        /* 95/96 是减法余额（derived），不是量测值：单独打 derived=1，任何下游都不许把它当量测段 */
        if(k==95 || k==96) printf("SEG slot=%u derived=1 cycles=%u calls=%u\n",k,(unsigned)pr_c[k],(unsigned)pr_n[k]);
        else               printf("SEG slot=%u derived=0 cycles=%u calls=%u\n",k,(unsigned)pr_c[k],(unsigned)pr_n[k]);
    }
    printf("STEPSUM=%lu\n",(unsigned long)pr_step_sum);
    printf("GENSPAN=%lu\n",(unsigned long)pr_gen_span);
    for(unsigned k=0;k<13;++k) if(pr_hist[k]) printf("NEWTON k=%u count=%u\n",k,(unsigned)pr_hist[k]);
}

static float bf(uint16_t x) {
    union { uint32_t u; float f; } v = {.u=(uint32_t)x << 16};
    return v.f;
}
static float rounded(float x) { return bf(course_bf16_rne_bits(x)); }
static float clamp(float x) { return x < 0x1p-16f ? 0x1p-16f : x > 0x1p16f ? 0x1p16f : x; }
static int32_t rne_float(float x) {
    int32_t q=(int32_t)x;
    if(x < (float)q) --q;
    float r=x-(float)q;
    return q+(r>0.5f || (r==0.5f && (q&1)));
}
static int64_t rne_div(int64_t n, int64_t d) {
    uint64_t a=n<0 ? (uint64_t)(-(n+1))+1u : (uint64_t)n;
    uint64_t q=a/(uint64_t)d, r=a%(uint64_t)d;
    if(r*2u>(uint64_t)d || (r*2u==(uint64_t)d && (q&1u))) ++q;
    return n<0 ? -(int64_t)q : (int64_t)q;
}
static int64_t rne15(int64_t n) {
    /* B2: n/32768 RNE via shift+mask, bit-exact with rne_div(n,32768). */
    uint64_t a=n<0 ? (uint64_t)(-(n+1))+1u : (uint64_t)n;
    uint64_t q=a>>15, r=a&0x7fffu;
    if(r>0x4000u || (r==0x4000u && (q&1u))) ++q;
    return n<0 ? -(int64_t)q : (int64_t)q;
}
static float quantize(const float *x, unsigned n, int8_t *out) {
    uint32_t _t0=pr_rd(); unsigned _site=pr_site;
    float peak=0;
    for(unsigned i=0;i<n;++i) { float a=x[i]<0 ? -x[i] : x[i]; if(a>peak) peak=a; }
    float s=peak ? clamp(peak/127.0f) : 1.0f;
    for(unsigned i=0;i<n;++i) {
        int32_t q=rne_float(x[i]/s);
        out[i]=(int8_t)(q < -128 ? -128 : q > 127 ? 127 : q);
    }
    pr_c[_site]+=pr_rd()-_t0; pr_n[_site]+=1;
    return s;
}
static void matmul_q(const mini_native_model *m, unsigned id, const int8_t *a, float as,
                     unsigned in, unsigned out, unsigned transpose, float *y) {
    uint32_t _t0=pr_rd();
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
    pr_c[20+id]+=pr_rd()-_t0; pr_n[20+id]+=1;
}

static void matmul(const mini_native_model *m, unsigned id, const float *x,
                   unsigned in, unsigned out, unsigned transpose, float *y) {
    int8_t a[16];
    pr_site=80+id;                              /* 把内部 quantize 的时间单独记到 80+id，不出现在 40+id */
    float s=quantize(x,in,a)*m->scale[id];
    pr_site=5;
    uint32_t _t0=pr_rd();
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
    pr_c[40+id]+=pr_rd()-_t0; pr_n[40+id]+=1;
}

static void norm(const mini_native_model *m, unsigned id, const float *x, float *y) {
    uint32_t t0=pr_rd(), t1, t2, t3;
    float sum=0;
    for(unsigned j=0;j<16;++j) sum+=x[j]*x[j];
    float target=sum/16.0f+0.000001f, root=target>1.0f ? target : 1.0f;
    t1=pr_rd();
    {   /* 牛顿迭代：算术与父版逐字相同，只额外判断「新值与旧值按位相等」记直方图 */
        unsigned first=0;
        for(unsigned j=0;j<12;++j) {
            float nr=0.5f*(root+target/root);
            if(!first && nr==root) first=j+1;
            root=nr;
        }
        ++pr_hist[first];
    }
    t2=pr_rd();
    {   /* M4 · norm 权重常量表（父版 91 行）。位一致依据：int8 权重乘 scale 的乘积只由 id 与模型决定，
           首次按 id 算好后直接取用；float 乘法确定性、文件头要求不开 fast-math 与 FP 收缩，同一对操作数同一顺序 ⇒ 逐位相同。
           表槽按**具名 id**映射（MINI_FINAL_NORM=2 / MINI_ATTN_NORM=3 / MINI_MOE_NORM=4），三种 norm 调用点全部命中；
           其它 id 走父版原式兜底，不写表、不越界。 */
        static float tbl[3][16]; static unsigned have[3];
        int slot = id==MINI_FINAL_NORM ? 0 : id==MINI_ATTN_NORM ? 1 : id==MINI_MOE_NORM ? 2 : -1;
        if(slot>=0) {
            if(!have[slot]) { for(unsigned j=0;j<16;++j) tbl[slot][j]=(float)m->weight[id][j]*m->scale[id]; have[slot]=1; }
            for(unsigned j=0;j<16;++j) y[j]=rounded((x[j]/root)*tbl[slot][j]);
        } else {
            for(unsigned j=0;j<16;++j) y[j]=rounded((x[j]/root)*((float)m->weight[id][j]*m->scale[id]));
        }
    }
    t3=pr_rd();
    pr_c[60+id]+=t3-t0; pr_n[60+id]+=1;        /* 旧段号 60+id 保持原义：整段 norm */
    if(id==MINI_FINAL_NORM)      { pr_c[70]+=t1-t0; pr_n[70]+=1; pr_c[71]+=t2-t1; pr_n[71]+=1; pr_c[72]+=t3-t2; pr_n[72]+=1; }
    else if(id==MINI_ATTN_NORM)  { pr_c[73]+=t1-t0; pr_n[73]+=1; pr_c[74]+=t2-t1; pr_n[74]+=1; pr_c[75]+=t3-t2; pr_n[75]+=1; }
    else if(id==MINI_MOE_NORM)   { pr_c[76]+=t1-t0; pr_n[76]+=1; pr_c[77]+=t2-t1; pr_n[77]+=1; pr_c[78]+=t3-t2; pr_n[78]+=1; }
}
static void rope(float *x, unsigned position) {
    uint32_t _t0=pr_rd();
    for(unsigned pair=0;pair<2;++pair) {
        float a=(float)position*(pair ? 0.01f : 1.0f);
        while(a>3.14159265358979323846f) a-=6.28318530717958647692f;
        float a2=a*a;
        float s=-0.0000000250521084f;
        s=0.0000027557319224f+a2*s; s=-0.0001984126984127f+a2*s;
        s=0.0083333333333333f+a2*s; s=-0.1666666666666667f+a2*s;
        s=a*(1.0f+a2*s);
        float c=0.0000000020876757f;
        c=-0.0000002755731922f+a2*c; c=0.0000248015873016f+a2*c;
        c=-0.0013888888888889f+a2*c; c=0.0416666666666667f+a2*c;
        c=-0.5f+a2*c; c=1.0f+a2*c;
        float even=x[2*pair], odd=x[2*pair+1];
        x[2*pair]=rounded(even*c-odd*s); x[2*pair+1]=rounded(even*s+odd*c);
    }
    pr_c[10]+=pr_rd()-_t0; pr_n[10]+=1;
}

int mini_native_scalar_attention(void *user, unsigned prefill, unsigned rows,
    unsigned length, const int8_t *query, const int8_t *keys,
    const int8_t *iq, const int8_t *ik, float score_scale, float index_scale,
    float value_scale, uint16_t *output) {
    (void)user;
    if(!rows || rows>length || length>32) return -1;
    for(unsigned row=0;row<rows;++row) {
        unsigned visible=length-rows+row+1, ids[32], count=visible;
        int16_t scores[32];
        for(unsigned t=0;t<visible;++t) {
            ids[t]=t;
            int32_t a=0;
            for(unsigned j=0;j<8;++j) a+=(int32_t)iq[row*8+j]*ik[t*8+j];
            if(course_int32_scale_to_q5_11(a,index_scale,&scores[t])) return -2;
        }
        if(prefill) {
            for(unsigned i=0;i<visible;++i) for(unsigned j=i+1;j<visible;++j)
                if(scores[ids[j]]>scores[ids[i]] || (scores[ids[j]]==scores[ids[i]] && ids[j]<ids[i])) {
                    unsigned tmp=ids[i]; ids[i]=ids[j]; ids[j]=tmp;
                }
            if(count>4) count=4;
        }
        int32_t maximum=0, denominator=0;
        int64_t numerator[8]={0};
        for(unsigned t=0;t<count;++t) {
            int32_t a=0; unsigned token=ids[t]; int16_t score;
            for(unsigned j=0;j<12;++j) a+=(int32_t)query[row*12+j]*keys[token*12+j];
            if(course_int32_scale_to_q5_11(a,score_scale,&score)) return -2;
            if(!t) {
                maximum=score; denominator=32768;
                for(unsigned j=0;j<8;++j) numerator[j]=(int32_t)keys[token*12+j]*32768;
            } else {
                int32_t next=maximum>score ? maximum : score;
                int32_t old=course_exp_neg_q15(maximum-next), added=course_exp_neg_q15(score-next);
                denominator=(int32_t)rne15((int64_t)denominator*old)+added;
                for(unsigned j=0;j<8;++j) numerator[j]=rne15(numerator[j]*old)+(int32_t)keys[token*12+j]*added;
                maximum=next;
            }
        }
        for(unsigned j=0;j<8;++j) {
            int32_t q=(int32_t)rne_div(numerator[j]*65536,denominator);
            output[row*8+j]=course_bf16_rne_bits(((float)q/65536.0f)*value_scale);
        }
    }
    return 0;
}

int mini_native_scalar_expert(void *user, unsigned expert, const int8_t *x,
    float input_scale, const mini_native_model *m, uint16_t *out) {
    (void)user;
    if(expert>2) return -1;
    unsigned gate=expert==2 ? MINI_SHARED_GATE : MINI_GATE;
    unsigned up=expert==2 ? MINI_SHARED_UP : MINI_UP;
    unsigned down=expert==2 ? MINI_SHARED_DOWN : MINI_DOWN;
    unsigned offset=expert==2 ? 0 : expert*256;
    int8_t intermediate[16];
    int32_t gate_acc[16], up_acc[16];
    const int8_t *wg=m->weight[gate]+offset, *wu=m->weight[up]+offset, *wd=m->weight[down]+offset;
    const float gs=input_scale*m->scale[gate], us=input_scale*m->scale[up], ds=0x1p-6f*m->scale[down];
    for(unsigned jb=0;jb<16;jb+=2) {
        int32_t a0=0,a1=0,b0=0,b1=0;
        const int8_t *pg=wg+jb, *pu=wu+jb;
        for(unsigned k=0;k<16;++k) {
            int32_t xk=x[k];
            a0+=xk*pg[0]; a1+=xk*pg[1];
            b0+=xk*pu[0]; b1+=xk*pu[1];
            pg+=16; pu+=16;
        }
        gate_acc[jb]=a0; gate_acc[jb+1]=a1; up_acc[jb]=b0; up_acc[jb+1]=b1;
    }
    for(unsigned j=0;j<16;++j) {
        int16_t g,u;
        if(course_int32_scale_to_q5_11(gate_acc[j],gs,&g) ||
           course_int32_scale_to_q5_11(up_acc[j],us,&u) ||
           course_q22_requantize_int8((int64_t)course_silu_q11(g)*u,0x1p-6f,&intermediate[j])) return -2;
    }
    for(unsigned jb=0;jb<16;jb+=2) {
        int32_t c0=0,c1=0;
        const int8_t *pd=wd+jb;
        for(unsigned k=0;k<16;++k) {
            int32_t hk=intermediate[k];
            c0+=hk*pd[0]; c1+=hk*pd[1];
            pd+=16;
        }
        out[jb]=course_bf16_rne_bits((float)c0*ds);
        out[jb+1]=course_bf16_rne_bits((float)c1*ds);
    }
    return 0;
}

int mini_native_generate(const mini_native_model *m, const uint32_t *prompt,
    unsigned prompt_count, const mini_native_backend *backend, mini_native_result *result) {
    if(!m || !prompt || !result || !prompt_count || prompt_count+12>32) return -1;
    uint32_t t_gen0=pr_rd(), t_a, t_b;          /* t_gen0 = generate 入口快照；t_a/t_b = 复用的边界快照 */
    for(unsigned i=0;i<MINI_TENSOR_COUNT;++i)
        if(!m->weight[i] || !(m->scale[i]>=0x1p-16f && m->scale[i]<=0x1p16f)) return -1;
    for(unsigned i=0;i<prompt_count;++i) if(prompt[i]>=256) return -1;
    if(backend && (!backend->attention || !backend->expert)) return -1;
    mini_attention_fn attention=backend ? backend->attention : mini_native_scalar_attention;
    mini_expert_fn expert_fn=backend ? backend->expert : mini_native_scalar_expert;
    void *user=backend ? backend->user : 0;
    memset(result,0,sizeof(*result));
    float (*cache)[12]=result->workspace.cache, (*index_cache)[8]=result->workspace.index_cache;
    float (*hidden)[16]=result->workspace.hidden, (*normalized)[16]=result->workspace.normalized;
    float (*queries)[12]=result->workspace.queries, (*index_queries)[8]=result->workspace.index_queries;
    int8_t (*ki)[12]=result->workspace.ki, (*iki)[8]=result->workspace.iki;
    int8_t (*qi)[12]=result->workspace.qi, (*iqi)[8]=result->workspace.iqi;
    uint16_t (*attended)[8]=result->workspace.attended;
    pr_gen_t0=t_gen0;
    pr_pro=(uint32_t)(pr_rd()-t_gen0); pr_c[94]=pr_pro; pr_n[94]=1;   /* 94 = generate 序言 */
    unsigned length=0;
    for(unsigned step=0;step<12;++step) {
        uint32_t t_s0=pr_rd();
        unsigned rows=step ? 1 : prompt_count, start=length;
        length+=rows;
        for(unsigned row=0;row<rows;++row) {
            unsigned token=step ? result->tokens[step-1] : prompt[row];
            t_a=pr_rd();
            for(unsigned j=0;j<16;++j) hidden[row][j]=rounded((float)m->weight[MINI_EMBEDDING][token*16+j]*m->scale[MINI_EMBEDDING]);
            t_b=pr_rd(); pr_c[9]+=t_b-t_a; pr_n[9]+=1;
            norm(m,MINI_ATTN_NORM,hidden[row],normalized[row]);
            pr_site=8; int8_t actq[16]; float acts=quantize(normalized[row],16,actq); pr_site=5;
            matmul_q(m,MINI_CKV,actq,acts,16,8,0,cache[start+row]);
            matmul_q(m,MINI_KPE,actq,acts,16,4,0,cache[start+row]+8);
            rope(cache[start+row]+8,start+row);
            matmul_q(m,MINI_INDEX_K,actq,acts,16,8,0,index_cache[start+row]);
            matmul_q(m,MINI_Q_NOPE,actq,acts,16,8,0,queries[row]);
            matmul_q(m,MINI_Q_PE,actq,acts,16,4,0,queries[row]+8);
            rope(queries[row]+8,start+row);
            matmul_q(m,MINI_INDEX_Q,actq,acts,16,8,0,index_queries[row]);
        }
        /* M1 · KV / index_cache 增量量化（父版 236/237 行）。位一致依据：旧行即第 0 至 start-1 行在后续 step 不再被写
           （227/228 只写 start+row，229 只改该行的 +8..+11），所以全量峰值单调不减；新增行峰值 <= 旧峰值时
           峰值与 s=clamp(peak/127) 都不变，int8 只由 s 与该元素自身决定，旧行 int8 保持即与全量重量化逐元素相同。 */
        static float kv_peak, ikv_peak, kv_s, ikv_s; static unsigned kv_done;
        if(start==0) { kv_peak=0; ikv_peak=0; kv_s=0; ikv_s=0; kv_done=0; }
        float ks, iks, kvnp=0, ikvnp=0;
        float *cf=&cache[0][0], *icf=&index_cache[0][0];
        int8_t *kif=&ki[0][0], *ikif=&iki[0][0];
        t_a=pr_rd();
        for(unsigned i=start*12;i<length*12;++i) { float a=cf[i]<0 ? -cf[i] : cf[i]; if(a>kvnp) kvnp=a; }
        t_b=pr_rd(); pr_c[16]+=t_b-t_a; pr_n[16]+=1;
        t_a=pr_rd();
        for(unsigned i=start*8;i<length*8;++i) { float a=icf[i]<0 ? -icf[i] : icf[i]; if(a>ikvnp) ikvnp=a; }
        t_b=pr_rd(); pr_c[17]+=t_b-t_a; pr_n[17]+=1;
        if(!kv_done || kvnp>kv_peak) {   /* 峰值改变（或 step 0 全是新增行）→ 全量重量化，与父版同式同序 */
            pr_site=0; ks=quantize(&cache[0][0],length*12,&ki[0][0]); kv_s=ks; pr_site=5;
            if(kvnp>kv_peak) kv_peak=kvnp;
        } else {                          /* 标量不变 → 只量化新增行，逐元素与 quantize 第 38/39 行同式 */
            t_a=pr_rd();
            for(unsigned i=start*12;i<length*12;++i) {
                int32_t q=rne_float(cf[i]/kv_s);
                kif[i]=(int8_t)(q < -128 ? -128 : q > 127 ? 127 : q);
            }
            t_b=pr_rd(); pr_c[6]+=t_b-t_a; pr_n[6]+=1;
            ks=kv_s;
        }
        if(!kv_done || ikvnp>ikv_peak) {
            pr_site=1; iks=quantize(&index_cache[0][0],length*8,&iki[0][0]); ikv_s=iks; pr_site=5;
            if(ikvnp>ikv_peak) ikv_peak=ikvnp;
        } else {
            t_a=pr_rd();
            for(unsigned i=start*8;i<length*8;++i) {
                int32_t q=rne_float(icf[i]/ikv_s);
                ikif[i]=(int8_t)(q < -128 ? -128 : q > 127 ? 127 : q);
            }
            t_b=pr_rd(); pr_c[7]+=t_b-t_a; pr_n[7]+=1;
            iks=ikv_s;
        }
        kv_done=length;
        pr_site=2; float qs=quantize(&queries[0][0],rows*12,&qi[0][0]); pr_site=5;
        pr_site=3; float iqs=quantize(&index_queries[0][0],rows*8,&iqi[0][0]); pr_site=5;
        float score=clamp((qs*ks)/3.4641016151377544f), index=clamp(iqs*iks);
        t_a=pr_rd();
        if(attention(user,step==0,rows,length,&qi[0][0],&ki[0][0],&iqi[0][0],&iki[0][0],score,index,ks,&attended[0][0])) return -2;
        t_b=pr_rd(); pr_c[11]+=t_b-t_a; pr_n[11]+=1;
        if(step) ++result->p2_calls; else ++result->p1_calls;
        for(unsigned row=0;row<rows;++row) {
            float value[8], projected[16], router[2]; int8_t activation[16]; uint16_t routed[16], shared[16];
            t_a=pr_rd();
            for(unsigned j=0;j<8;++j) value[j]=bf(attended[row][j]);
            t_b=pr_rd(); pr_c[18]+=t_b-t_a; pr_n[18]+=1;
            matmul(m,MINI_ATTN_OUT,value,8,16,0,projected);
            t_a=pr_rd();
            for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+projected[j]);
            t_b=pr_rd(); pr_c[14]+=t_b-t_a; pr_n[14]+=1;
            norm(m,MINI_MOE_NORM,hidden[row],normalized[row]);
            /* M2 · 复用 router 的量化输入（父版 249/251 行）。位一致依据：第 67 行 matmul 内部对同一 normalized[row]、
               同一 n=16 做的 quantize 与第 251 行的 quantize 是同一输入同一函数；先量化一次，router 改用 matmul_q
               复用同一 a 与同一 s——matmul_q 的 s*m->scale[id] 与原式 quantize 结果*m->scale[id] 同一乘序，累加与 rounded 同式。 */
            pr_site=4; float s=quantize(normalized[row],16,activation); pr_site=5;
            matmul_q(m,MINI_ROUTER,activation,s,16,2,0,router);
            unsigned expert=router[1]>router[0] ? 1 : 0;
            t_a=pr_rd();
            if(expert_fn(user,expert,activation,s,m,routed) || expert_fn(user,2,activation,s,m,shared)) return -3;
            t_b=pr_rd(); pr_c[12]+=t_b-t_a; pr_n[12]+=2;
            result->p3_calls+=2;
            t_a=pr_rd();
            for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+(bf(routed[j])+bf(shared[j])));
            t_b=pr_rd(); pr_c[15]+=t_b-t_a; pr_n[15]+=1;
        }
        float final[16], logits[256];
        norm(m,MINI_FINAL_NORM,hidden[rows-1],final);
        matmul(m,MINI_LM_HEAD,final,16,256,1,logits);
        unsigned best=0;
        t_a=pr_rd();
        for(unsigned j=0;j<16;++j) result->final_hidden[step][j]=course_bf16_rne_bits(final[j]);
        t_b=pr_rd(); pr_c[19]+=t_b-t_a; pr_n[19]+=1;
        t_a=pr_rd();
        for(unsigned j=0;j<256;++j) {
            /* M3 · 去掉 logits 的第二次 bf16（父版 262 行）。位一致依据：logits[j] 由 matmul 第 82 行 rounded 写出，
               rounded 等于 bf 套 course_bf16_rne_bits，已把值取整为 bf16 可表示数（低 16 位尾数为 0）；对已可表示的
               尾数再做一次 RNE 是恒等，故直接取该 float 的高 16 位与 course_bf16_rne_bits 逐值相同，argmax 比较对象不变。 */
            uint32_t ub; memcpy(&ub,&logits[j],sizeof ub);
            result->logits[step][j]=(uint16_t)(ub>>16);
            if(logits[j]>logits[best]) best=j;
        }
        t_b=pr_rd(); pr_c[13]+=t_b-t_a; pr_n[13]+=1;
        result->tokens[result->count++]=best;
        if(backend && backend->step_complete) backend->step_complete(user,step,best);
        { uint32_t t_s1=pr_rd(); pr_step_sum+=(uint32_t)(t_s1-t_s0); }   /* 步 span：含 step_complete */
        if(best==4) break;
    }
    { uint32_t t_end=pr_rd(); pr_gen_span=(uint32_t)(t_end-pr_gen_t0); }
    { uint32_t f0=pr_rd(); pr_flush(); { uint32_t f1=pr_rd(); pr_c[97]=f1-f0; pr_n[97]=1;
        /* 97 的真量测值 = 本行之前整个 pr_flush() 的周期；本行自己的 printf 不在该值内（已在 t1 之后） */
        printf("SEG slot=97 derived=0 cycles=%u calls=1 (flush printf, excluding this line)\n",(unsigned)(f1-f0)); } }
    return 0;
}
