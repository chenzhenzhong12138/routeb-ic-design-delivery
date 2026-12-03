#!/usr/bin/env python3
# 生成 attr3_q02.cu / attr3_q06.cu：沿用 attr2 的 csrr 计时手法（t10_rdcycle / 0xb00+0xb80），
# 再补 1) mini_native_scalar_expert 入口/出口外框；2) S1..S4 四个内层计数器。
# 只增计时，不改算术、不加 barrier、不改 CUCC 参数。
import sys, os

SRC = "/mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/src"

PATCHES = [
("""    uint64_t gen_start_cycle, gen_end_cycle, step_cycle[12];
    uint64_t sec[2][4];""",
 """    uint64_t gen_start_cycle, gen_end_cycle, step_cycle[12];
    uint64_t sec[2][4];
    // attr3 追加：sub[phase][0..3]=S1..S4, [4]=expert 两次调用外框, [5]=整 row expert 段外框
    uint64_t sub[2][6];
    unsigned sub_rows[2];"""),

("""__device__ int mini_native_scalar_expert(void *, unsigned, const int8_t *, float,
    const mini_native_model *, uint16_t *);""",
 """__device__ int mini_native_scalar_expert(void *, unsigned, const int8_t *, float,
    const mini_native_model *, uint16_t *, uint64_t *);"""),

("""__device__ int mini_native_scalar_expert(void *user, unsigned expert, const int8_t *x,
    float input_scale, const mini_native_model *m, uint16_t *out) {
    (void)user;""",
 """__device__ int mini_native_scalar_expert(void *user, unsigned expert, const int8_t *x,
    float input_scale, const mini_native_model *m, uint16_t *out, uint64_t *tm) {
    (void)user;
    uint64_t _e0=t10_rdcycle(); // 外框起点：expert 段入口"""),

("""        int32_t ga=0, ua=0; int16_t g,u;
        for(unsigned k=0;k<16;++k) {
            ga+=(int32_t)x[k]*m->weight[gate][offset+k*16+j];
            ua+=(int32_t)x[k]*m->weight[up][offset+k*16+j];
        }
        if(course_int32_scale_to_q5_11(ga,input_scale*m->scale[gate],&g) ||
           course_int32_scale_to_q5_11(ua,input_scale*m->scale[up],&u) ||
           course_q22_requantize_int8((int64_t)course_silu_q11(g)*u,0x1p-6f,&intermediate[j])) return -2;""",
 """        int32_t ga=0, ua=0; int16_t g,u;
        uint64_t _j0=t10_rdcycle();
        for(unsigned k=0;k<16;++k) {
            ga+=(int32_t)x[k]*m->weight[gate][offset+k*16+j];
            ua+=(int32_t)x[k]*m->weight[up][offset+k*16+j];
        }
        uint64_t _j1=t10_rdcycle(); tm[0]+=_j1-_j0;
        if(course_int32_scale_to_q5_11(ga,input_scale*m->scale[gate],&g) ||
           course_int32_scale_to_q5_11(ua,input_scale*m->scale[up],&u) ||
           course_q22_requantize_int8((int64_t)course_silu_q11(g)*u,0x1p-6f,&intermediate[j])) return -2;
        tm[1]+=t10_rdcycle()-_j1;"""),

("""    for(unsigned j=0;j<16;++j) {
        int32_t acc=0;
        for(unsigned k=0;k<16;++k) acc+=(int32_t)intermediate[k]*m->weight[down][offset+k*16+j];
        out[j]=course_bf16_rne_bits((float)acc*(0x1p-6f*m->scale[down]));
    }
    return 0;""",
 """    uint64_t _d0=t10_rdcycle();
    for(unsigned j=0;j<16;++j) {
        int32_t acc=0;
        for(unsigned k=0;k<16;++k) acc+=(int32_t)intermediate[k]*m->weight[down][offset+k*16+j];
        out[j]=course_bf16_rne_bits((float)acc*(0x1p-6f*m->scale[down]));
    }
    tm[2]+=t10_rdcycle()-_d0;
    tm[3]+=t10_rdcycle()-_e0;
    return 0;"""),

# attr2/port 的 row 体顺序是 norm(MOE_NORM) -> matmul(ROUTER) -> quantize -> 两次 expert。
# S1 覆盖这三步（语义同任务书 S1：归一化+路由+量化），不拆成两个数。
("""        for(unsigned row=0;row<rows;++row) {
            float value[8], projected[16], router[2]; int8_t activation[16]; uint16_t routed[16], shared[16];
            for(unsigned j=0;j<8;++j) value[j]=bf(attended[row][j]);
            matmul(m,MINI_ATTN_OUT,value,8,16,0,projected);
            for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+projected[j]);
            norm(m,MINI_MOE_NORM,hidden[row],normalized[row]);
            matmul(m,MINI_ROUTER,normalized[row],16,2,0,router);
            unsigned expert=router[1]>router[0] ? 1 : 0;
            float s=quantize(normalized[row],16,activation);
            if(mini_native_scalar_expert(user,expert,activation,s,m,routed) || mini_native_scalar_expert(user,2,activation,s,m,shared)) return -3;
            result->p3_calls+=2;
            for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+(bf(routed[j])+bf(shared[j])));
        }""",
 """        unsigned phase=step?1:0;
        result->sub_rows[phase]+=rows;
        for(unsigned row=0;row<rows;++row) {
            uint64_t _o0=t10_rdcycle(); // 外框起点：整 row expert 段（与 S9 attr2 的 expert 段同一区间）
            float value[8], projected[16], router[2]; int8_t activation[16]; uint16_t routed[16], shared[16];
            for(unsigned j=0;j<8;++j) value[j]=bf(attended[row][j]);
            matmul(m,MINI_ATTN_OUT,value,8,16,0,projected);
            for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+projected[j]);
            uint64_t _s1=t10_rdcycle();
            norm(m,MINI_MOE_NORM,hidden[row],normalized[row]);
            matmul(m,MINI_ROUTER,normalized[row],16,2,0,router);
            float s=quantize(normalized[row],16,activation);
            result->sub[phase][0]+=t10_rdcycle()-_s1;
            unsigned expert=router[1]>router[0] ? 1 : 0;
            uint64_t tm[4]={0,0,0,0};
            if(mini_native_scalar_expert(user,expert,activation,s,m,routed,tm) || mini_native_scalar_expert(user,2,activation,s,m,shared,tm)) return -3;
            result->sub[phase][1]+=tm[0]; result->sub[phase][2]+=tm[1];
            result->sub[phase][3]+=tm[2]; result->sub[phase][4]+=tm[3];
            result->p3_calls+=2;
            for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+(bf(routed[j])+bf(shared[j])));
            result->sub[phase][5]+=t10_rdcycle()-_o0;
        }"""),

("""    printf("STUDENT_NATIVE_SECTION prefill_proj_q=%llu""",
 """    for(unsigned ph=0;ph<2;++ph)
        printf("STUDENT_NATIVE_SUB phase=%s rows=%u s1=%llu s2=%llu s3=%llu s4=%llu outer_call=%llu outer_row=%llu\\n",
            ph?"decode":"prefill", result->sub_rows[ph],
            (unsigned long long)result->sub[ph][0],(unsigned long long)result->sub[ph][1],
            (unsigned long long)result->sub[ph][2],(unsigned long long)result->sub[ph][3],
            (unsigned long long)result->sub[ph][4],(unsigned long long)result->sub[ph][5]);
    printf("STUDENT_NATIVE_SECTION prefill_proj_q=%llu"""),
]

def gen(q):
    src = os.path.join(SRC, "attr2_q%s.cu" % q)
    dst = os.path.join(SRC, "attr3_q%s.cu" % q)
    t = open(src, encoding="utf-8").read()
    for i, (old, new) in enumerate(PATCHES, 1):
        n = t.count(old)
        if n != 1:
            sys.exit("PATCH %d 在 q%s 匹配 %d 次（应为 1）" % (i, q, n))
        t = t.replace(old, new)
    open(dst, "w", encoding="utf-8").write(t)
    print("attr3_q%s.cu 生成 bytes=%d" % (q, len(t.encode())))

for q in ("02", "06"):
    gen(q)
