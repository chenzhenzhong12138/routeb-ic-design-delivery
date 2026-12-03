/* S12G-A A/disasm 的 rv32 设备口径 TU：前缀逐字取自本轮候选，函数逐字取自 S11 未改源码。
 * 仅用于反汇编定位，不参与任何构建/运行；cuda_runtime/stdio/stdlib 是宿主头，设备编译不需要，故去掉。 */
#include <stdint.h>
#define __host__
#define __device__
#define __global__

#include <stdint.h>

#include "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/software/include/numeric_luts.h"

__device__ static const uint16_t *gpu_exp_lut_device;
__device__ static const int16_t *gpu_silu_lut_device;

#ifdef COURSE_PROMOTION_RUNTIME_INLINE
#define COURSE_GPU_FIXED_ATTR __attribute__((always_inline)) inline
#ifdef COURSE_PROMOTION_CANDIDATE_ID
__device__ __attribute__((used)) static volatile const char course_promotion_candidate_identity[] =
    COURSE_PROMOTION_CANDIDATE_ID;
#define COURSE_GPU_CANDIDATE_GUARD() do { \
    if (course_promotion_candidate_identity[0] == '\0') return; \
} while (0)
#endif
#else
#define COURSE_GPU_FIXED_ATTR __attribute__((noinline, optnone))
#define COURSE_GPU_CANDIDATE_GUARD() do { } while (0)
#endif

// chipStar's optimized SPIR-V can materialize these C++ overloads before the
// RV32 archive link. Define them in the device module so O2 never depends on
// an unresolved host/libstdc++ symbol.
__device__ __attribute__((used, always_inline)) inline short abs(short value) {
    return value < 0 ? (short)-value : value;
}
__device__ __attribute__((used, always_inline)) inline int abs(int value) {
    return value < 0 ? -value : value;
}
__device__ __attribute__((used, always_inline)) inline long abs(long value) {
    return value < 0 ? -value : value;
}
__device__ __attribute__((used, noinline, optnone)) long popcount(long value) {
    unsigned long bits = (unsigned long)value;
    bits = bits - ((bits >> 1) & 0x55555555ul);
    bits = (bits & 0x33333333ul) + ((bits >> 2) & 0x33333333ul);
    bits = (bits + (bits >> 4)) & 0x0f0f0f0ful;
    bits += bits >> 8;
    bits += bits >> 16;
    return (long)(bits & 0x3ful);
}

__host__ __device__ static uint32_t gpu_float_bits(float value) {
    union { float f; uint32_t u; } bits = {value};
    return bits.u;
}

// LLVM's SPIR-V optimizer otherwise folds the usual signed-magnitude idiom
// into OpenCL.std s_abs.  The locked chipStar runtime then asks for abs(long)
// and abs(int) from its separate device library before Vortex's final RV32
// link can see our compatibility archive.  Keep just this two-instruction
// boundary opaque; the surrounding promotion primitives remain inlinable.
__host__ __device__ __attribute__((noinline, optnone)) static uint32_t
gpu_signed_magnitude_i32(int32_t value) {
    uint32_t raw = (uint32_t)value;
    uint32_t sign_mask = 0u - (raw >> 31);
    return (raw ^ sign_mask) - sign_mask;
}

__host__ __device__ __attribute__((noinline, optnone)) static uint64_t
gpu_signed_magnitude_i64(int64_t value) {
    uint64_t raw = (uint64_t)value;
    uint64_t sign_mask = UINT64_C(0) - (raw >> 63);
    return (raw ^ sign_mask) - sign_mask;
}

__host__ __device__ COURSE_GPU_FIXED_ATTR static uint64_t gpu_round_even_u64(
    uint64_t numerator, uint64_t denominator
) {
    uint64_t quotient, remainder;
    if (denominator && !(denominator & (denominator - 1u))) {
        unsigned shift = 0;
        for (uint64_t probe = denominator; probe > 1u; probe >>= 1) ++shift;
        quotient = numerator >> shift;
        remainder = numerator & (denominator - 1u);
    } else {
        quotient = numerator / denominator;
        remainder = numerator % denominator;
    }
    uint64_t half = denominator >> 1;
    if (remainder > half || (remainder == half && !(denominator & 1u) &&
                             (quotient & 1u))) ++quotient;
    return quotient;
}

__host__ __device__ COURSE_GPU_FIXED_ATTR static int32_t gpu_round_q11_to_q6(int32_t value) {
    uint32_t magnitude = gpu_signed_magnitude_i32(value);
    uint32_t quotient = magnitude >> 5;
    uint32_t remainder = magnitude & 31u;
    if (remainder > 16u || (remainder == 16u && (quotient & 1u))) ++quotient;
    return value < 0 ? -(int32_t)quotient : (int32_t)quotient;
}

__host__ __device__ uint16_t course_gpu_bf16_rne_bits(float value) {
    uint32_t bits = gpu_float_bits(value);
    uint32_t upper = bits >> 16;
    uint32_t lower = bits & 0xffffu;
    if (lower > 0x8000u || (lower == 0x8000u && (upper & 1u))) ++upper;
    return (uint16_t)upper;
}

__host__ __device__ uint16_t course_gpu_exp_neg_q15(int32_t delta_q5_11) {
    if (delta_q5_11 > 0) delta_q5_11 = 0;
    if (delta_q5_11 < -32768) delta_q5_11 = -32768;
    int32_t index = gpu_round_q11_to_q6(delta_q5_11) + 1024;
#if defined(__HIP_DEVICE_COMPILE__) || defined(__CUDA_ARCH__)
    return gpu_exp_lut_device[index];
#else
    return course_exp_q15_q6_lut[index];
#endif
}

__host__ __device__ int16_t course_gpu_silu_q11(int32_t value_q5_11) {
    if (value_q5_11 > 32767) value_q5_11 = 32767;
    if (value_q5_11 < -32768) value_q5_11 = -32768;
    int32_t index = gpu_round_q11_to_q6(value_q5_11);
    if (index > 1024) index = 1024;
    if (index < -1024) index = -1024;
#if defined(__HIP_DEVICE_COMPILE__) || defined(__CUDA_ARCH__)
    return gpu_silu_lut_device[index + 1024];
#else
    return course_silu_q11_q6_lut[index + 1024];
#endif
}

__host__ __device__ COURSE_GPU_FIXED_ATTR int course_gpu_int32_scale_to_q5_11(
    int32_t value, float scale, int16_t *result
) {
    if (!result) return -1;
    uint32_t bits = gpu_float_bits(scale);
    if ((bits & 0x7f800000u) == 0x7f800000u || !(bits & 0x7fffffffu) ||
        scale < 0x1p-16f || scale > 0x1p16f) return -2;
    int exponent = (int)((bits >> 23) & 0xffu);
    uint64_t significand = UINT64_C(0x800000) | (bits & 0x7fffffu);
    uint64_t magnitude = gpu_signed_magnitude_i64((int64_t)value);
    uint64_t product = magnitude * significand;
    int shift = exponent - 139;
    uint64_t scaled = shift >= 0 ? product << shift
        : gpu_round_even_u64(product, UINT64_C(1) << -shift);
    if (value < 0) *result = scaled >= 32768u ? INT16_MIN : (int16_t)-(int32_t)scaled;
    else *result = scaled >= 32767u ? INT16_MAX : (int16_t)scaled;
    return 0;
}

__host__ __device__ COURSE_GPU_FIXED_ATTR int course_gpu_q22_requantize_int8(
    int64_t value_q22, float scale, int8_t *result
) {
    if (!result) return -1;
    uint32_t bits = gpu_float_bits(scale);
    if ((bits & 0x7f800000u) == 0x7f800000u || !(bits & 0x7fffffffu) ||
        scale < 0x1p-16f || scale > 0x1p16f) return -2;
    if (value_q22 < -INT64_C(140737488355328) ||
        value_q22 > INT64_C(140737488355327)) return -3;
    int exponent = (int)((bits >> 23) & 0xffu);
    uint64_t significand = UINT64_C(0x800000) | (bits & 0x7fffffu);
    uint64_t magnitude = gpu_signed_magnitude_i64(value_q22);
    int shift = 128 - exponent;
    uint64_t numerator;
    if (shift >= 0) {
        if (magnitude > (UINT64_MAX >> shift)) {
            *result = value_q22 < 0 ? INT8_MIN : INT8_MAX;
            return 0;
        }
        numerator = magnitude << shift;
    } else numerator = magnitude >> -shift;
    uint64_t rounded = gpu_round_even_u64(numerator, significand);
    if (value_q22 < 0) *result = rounded >= 128u ? INT8_MIN : (int8_t)-(int32_t)rounded;
    else *result = rounded >= 127u ? INT8_MAX : (int8_t)rounded;
    return 0;
}

// ---- S11-GPU 唯一候选：expert 内固定 scale 0x1p-6 的重新量化直接路径 ----
// 原 course_gpu_q22_requantize_int8 对 2 的幂 significand 走 gpu_round_even_u64 的
// 23 次 probe>>=1 移位探测快路；scale 已知为常量时代数可以写死：
// RNE(mag*2^7 / 2^23) = RNE(mag / 2^16)。
// 链接属性必须与 gpu_round_even_u64 一致（noinline, optnone），否则加速会归因于内联。
__host__ __device__ COURSE_GPU_FIXED_ATTR static int32_t
gpu_requantize_silu_q11_times_int16_scale_2m6(int16_t silu_q11, int16_t operand_q5_11,
                                              int8_t *result) {
    if (!result) return -1;
    // 0x1p-6f 的指数域 = 121、significand = 0x800000，原函数三项 scale 检查恒定通过。
    int32_t product = (int32_t)silu_q11 * (int32_t)operand_q5_11;
    // |silu| <= 32768 且 |operand| <= 32768 => |product| <= 2^30 < 2^31，32 位域内无溢出。
    uint32_t magnitude = product < 0 ? (uint32_t)(-product) : (uint32_t)product;
    uint32_t quotient = magnitude >> 16;
    uint32_t remainder = magnitude & 0xffffu;
    // 与 gpu_round_even_u64(., 2^23) 同构：恰好一半取偶；2^16 为偶数，故 remainder==half 时看奇偶。
    if (remainder > 0x8000u || (remainder == 0x8000u && (quotient & 1u))) ++quotient;
    // 符号与饱和逐步同构，正负阈值不对称（负 128 / 正 127），原样保留。
    if (product < 0) *result = quotient >= 128u ? INT8_MIN : (int8_t)-(int32_t)quotient;
    else *result = quotient >= 127u ? INT8_MAX : (int8_t)quotient;
    return 0;
}
#define course_bf16_rne_bits course_gpu_bf16_rne_bits
#define course_exp_neg_q15 course_gpu_exp_neg_q15
#define course_silu_q11 course_gpu_silu_q11
#define course_int32_scale_to_q5_11 course_gpu_int32_scale_to_q5_11
#define course_q22_requantize_int8 course_gpu_q22_requantize_int8

// SPDX-License-Identifier: Apache-2.0
#ifndef STUDENT_MINI_NATIVE_NANO_H
#define STUDENT_MINI_NATIVE_NANO_H
#include <stdint.h>

// Order is explicit; deployment code maps named image segments to these IDs.
enum mini_tensor {
    MINI_EMBEDDING, MINI_LM_HEAD, MINI_FINAL_NORM, MINI_ATTN_NORM, MINI_MOE_NORM,
    MINI_Q_NOPE, MINI_Q_PE, MINI_INDEX_Q, MINI_CKV, MINI_KPE, MINI_INDEX_K,
    MINI_ATTN_OUT, MINI_ROUTER, MINI_GATE, MINI_UP, MINI_DOWN,
    MINI_SHARED_GATE, MINI_SHARED_UP, MINI_SHARED_DOWN, MINI_TENSOR_COUNT
};
typedef struct {
    const int8_t *weight[MINI_TENSOR_COUNT];
    float scale[MINI_TENSOR_COUNT];
} mini_native_model;

// All tensors are complete arrays, never checksums. Hardware backends must
// execute these calls on their named target; NULL callbacks mean scalar C only.
typedef int (*mini_attention_fn)(void *user, unsigned prefill, unsigned rows,
    unsigned length, const int8_t *query, const int8_t *keys,
    const int8_t *index_query, const int8_t *index_keys,
    float score_scale, float index_scale, float value_scale, uint16_t *output);
typedef int (*mini_expert_fn)(void *user, unsigned expert, const int8_t *input,
    float input_scale, const mini_native_model *model, uint16_t *output);
typedef struct {
    void *user;
    mini_attention_fn attention;
    mini_expert_fn expert;
    void (*step_complete)(void *user, unsigned step, uint32_t token);
} mini_native_backend;
typedef struct {
    float cache[32][12], index_cache[32][8];
    float hidden[32][16], normalized[32][16], queries[32][12], index_queries[32][8];
    int8_t ki[32][12], iki[32][8], qi[32][12], iqi[32][8];
    uint16_t attended[32][8];
} mini_native_workspace;
typedef struct {
    unsigned count, p1_calls, p2_calls, p3_calls;
    uint32_t tokens[12];
    uint16_t final_hidden[12][16];
    uint16_t logits[12][256];
    // Caller owns placement. RV32 firmware puts this in SDRAM, not the 8 KiB stack.
    mini_native_workspace workspace;
} mini_native_result;

__device__ int mini_native_scalar_attention(void *, unsigned, unsigned, unsigned,
    const int8_t *, const int8_t *, const int8_t *, const int8_t *,
    float, float, float, uint16_t *);
__device__ int mini_native_scalar_expert(void *, unsigned, const int8_t *, float,
    const mini_native_model *, uint16_t *);
__device__ int mini_native_generate(const mini_native_model *, const uint32_t *, unsigned,
    const mini_native_backend *, mini_native_result *);
#endif

// SPDX-License-Identifier: Apache-2.0
// Native one-layer autoregressive model. No answer/intent/position table.
// Compile without fast-math or FP contraction: binary32 boundaries are the ABI.

__device__ static float bf(uint16_t x) {
    union { uint32_t u; float f; } v = {.u=(uint32_t)x << 16};
    return v.f;
}
__device__ static float rounded(float x) { return bf(course_bf16_rne_bits(x)); }
__device__ static float clamp(float x) { return x < 0x1p-16f ? 0x1p-16f : x > 0x1p16f ? 0x1p16f : x; }
__device__ static int32_t rne_float(float x) {
    int32_t q=(int32_t)x;
    if(x < (float)q) --q;
    float r=x-(float)q;
    return q+(r>0.5f || (r==0.5f && (q&1)));
}
__device__ static int64_t rne_div(int64_t n, int64_t d) {
    uint64_t a=gpu_signed_magnitude_i64(n);
    uint64_t q=a/(uint64_t)d, r=a%(uint64_t)d;
    if(r*2u>(uint64_t)d || (r*2u==(uint64_t)d && (q&1u))) ++q;
    return n<0 ? -(int64_t)q : (int64_t)q;
}
__device__ static float quantize(const float *x, unsigned n, int8_t *out) {
    float peak=0;
    for(unsigned i=0;i<n;++i) { float a=x[i]<0 ? -x[i] : x[i]; if(a>peak) peak=a; }
    float s=peak ? clamp(peak/127.0f) : 1.0f;
    for(unsigned i=0;i<n;++i) {
        int32_t q=rne_float(x[i]/s);
        out[i]=(int8_t)(q < -128 ? -128 : q > 127 ? 127 : q);
    }
    return s;
}
__device__ static void matmul_q(const mini_native_model *m, unsigned id, const int8_t *a,
                   float as, unsigned in, unsigned out, unsigned transpose, float *y) {
    float s=as*m->scale[id];
    for(unsigned j=0;j<out;++j) {
        int32_t acc=0;
        for(unsigned k=0;k<in;++k)
            acc+=(int32_t)a[k]*m->weight[id][transpose ? j*in+k : k*out+j];
        y[j]=rounded((float)acc*s);
    }
}
__device__ static void matmul(const mini_native_model *m, unsigned id, const float *x,
                   unsigned in, unsigned out, unsigned transpose, float *y) {
    int8_t a[16];
    float s=quantize(x,in,a)*m->scale[id];
    for(unsigned j=0;j<out;++j) {
        int32_t acc=0;
        for(unsigned k=0;k<in;++k)
            acc+=(int32_t)a[k]*m->weight[id][transpose ? j*in+k : k*out+j];
        y[j]=rounded((float)acc*s);
    }
}
__device__ static void norm(const mini_native_model *m, unsigned id, const float *x, float *y) {
    float sum=0;
    for(unsigned j=0;j<16;++j) sum+=x[j]*x[j];
    float target=sum/16.0f+0.000001f, root=target>1.0f ? target : 1.0f;
    for(unsigned j=0;j<12;++j) root=0.5f*(root+target/root);
    for(unsigned j=0;j<16;++j) y[j]=rounded((x[j]/root)*((float)m->weight[id][j]*m->scale[id]));
}
__device__ static void rope(float *x, unsigned position) {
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
}


__device__ int attn_d(void *user, unsigned prefill, unsigned rows,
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
                denominator=(int32_t)rne_div((int64_t)denominator*old,32768)+added;
                for(unsigned j=0;j<8;++j) numerator[j]=rne_div(numerator[j]*old,32768)+(int32_t)keys[token*12+j]*added;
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
void *s12_keep[] = {(void *)&attn_d, (void *)&course_gpu_int32_scale_to_q5_11,
                    (void *)&rne_div, (void *)&course_gpu_exp_neg_q15,
                    (void *)&course_gpu_bf16_rne_bits};
