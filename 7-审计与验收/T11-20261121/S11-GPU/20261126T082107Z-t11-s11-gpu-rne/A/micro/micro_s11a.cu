/* S11G-A A/micro：三臂（空循环 / 原实现 / 新实现）同输入、同次数、同计时外框的设备小内核。
 * 原实现逐字复制自 S9 冻结源码 port1_q02.cu L58-63 / L72-89 / L150-175。
 * 新实现逐字同候选源新增 helper。第 4 臂 always_inline 仅作诊断，不进候选。
 * 计时：rdcycle 只包住整段循环，不逐次插桩。
 */
#include <cuda_runtime.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/software/include/numeric_luts.h"

/* chipStar 的 SPIR-V 优化会把有符号幅值惯用法折成 OpenCL.std abs，
 * 而锁定 runtime 会向设备库要 abs(short)/abs(int)/abs(long)。
 * 这三行兼容定义逐字取自 S9 冻结源码 port1_q02.cu L29-37（同一构建链必需）。 */
/* 注意：这里比 S9 的兼容定义多去掉了 inline —— 本小内核的第 4 臂是 always_inline，
 * 有符号幅值惯用法会被折成 OpenCL.std abs 并在设备链接期要 _Z3absi；
 * 只有真正落地的外部定义才能满足该 import（S9 里没有 always_inline 幅值路径，故不需要）。 */
__device__ __attribute__((used, always_inline)) inline short abs(short value) {
    return value < 0 ? (short)-value : value;
}
__device__ __attribute__((used, always_inline)) inline int abs(int value) {
    return value < 0 ? -value : value;
}
__device__ __attribute__((used, always_inline)) inline long abs(long value) {
    return value < 0 ? -value : value;
}

#define S11_NCALL 1024
#define S11_NREP 5
#define S11_CMPN 2048
#define S11_PAIRS 65536
#define S11_WIN_BASE 4096
#define S11_RDPROBE 256
#define S11_NCYC (S11_NREP * 3 + 1)

__host__ __device__ __attribute__((noinline, optnone)) static uint64_t
gpu_signed_magnitude_i64(int64_t value) {
    uint64_t raw = (uint64_t)value;
    uint64_t sign_mask = UINT64_C(0) - (raw >> 63);
    return (raw ^ sign_mask) - sign_mask;
}
__host__ __device__ __attribute__((noinline, optnone)) static uint64_t gpu_round_even_u64(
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
__host__ __device__ __attribute__((noinline, optnone)) static int gpu_q22_requantize_int8_orig(
    int64_t value_q22, float scale, int8_t *result
) {
    if (!result) return -1;
    uint32_t bits;
    { union { float f; uint32_t u; } b = {scale}; bits = b.u; }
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
__host__ __device__ __attribute__((noinline, optnone)) static int
gpu_requantize_silu_q11_times_int16_scale_2m6(int16_t silu_q11, int16_t operand_q5_11,
                                              int8_t *result) {
    if (!result) return -1;
    int32_t product = (int32_t)silu_q11 * (int32_t)operand_q5_11;
    uint32_t magnitude = product < 0 ? (uint32_t)(-product) : (uint32_t)product;
    uint32_t quotient = magnitude >> 16;
    uint32_t remainder = magnitude & 0xffffu;
    if (remainder > 0x8000u || (remainder == 0x8000u && (quotient & 1u))) ++quotient;
    if (product < 0) *result = quotient >= 128u ? INT8_MIN : (int8_t)-(int32_t)quotient;
    else *result = quotient >= 127u ? INT8_MAX : (int8_t)quotient;
    return 0;
}
/* 计时读法逐字沿用 S9 attr2p_q02.cu L244-249 的 t10_rdcycle（csrr 0xb00/0xb80，hi 双读防进位撕裂） */
__device__ static __attribute__((always_inline)) inline uint32_t s11_rdcyc(void) {
    uint32_t hi0, lo, hi1;
    do { __asm__ volatile ("csrr %0, 0xb80" : "=r"(hi0));
         __asm__ volatile ("csrr %0, 0xb00" : "=r"(lo));
         __asm__ volatile ("csrr %0, 0xb80" : "=r"(hi1)); } while (hi0 != hi1);
    return lo;
}

__global__ void micro_kernel(const int16_t *gv, const int16_t *uv,
                             int8_t *out_orig, int8_t *out_new,
                             uint32_t *cyc, int32_t *sink, int *rcerr) {
    if (threadIdx.x || blockIdx.x) return;
    int32_t acc = 0;
    int rcbad = 0;
    unsigned slot = 0;
    for (int rep = 0; rep < S11_NREP; ++rep) {
        unsigned base = (unsigned)S11_WIN_BASE + (unsigned)rep * S11_NCALL;
        uint32_t t0, t1;
        t0 = s11_rdcyc();
        for (unsigned i = 0; i < S11_NCALL; ++i) acc += (int32_t)gv[base + i] + (int32_t)uv[base + i];
        t1 = s11_rdcyc(); cyc[slot++] = t1 - t0;
        t0 = s11_rdcyc();
        for (unsigned i = 0; i < S11_NCALL; ++i) {
            int8_t r = 0;
            int rc = gpu_q22_requantize_int8_orig((int64_t)gv[base + i] * uv[base + i], 0x1p-6f, &r);
            if (rc) ++rcbad;
            acc += (int32_t)r;
        }
        t1 = s11_rdcyc(); cyc[slot++] = t1 - t0;
        t0 = s11_rdcyc();
        for (unsigned i = 0; i < S11_NCALL; ++i) {
            int8_t r = 0;
            int rc = gpu_requantize_silu_q11_times_int16_scale_2m6(gv[base + i], uv[base + i], &r);
            if (rc) ++rcbad;
            acc += (int32_t)r;
        }
        t1 = s11_rdcyc(); cyc[slot++] = t1 - t0;
    }
    {
        uint32_t t0 = s11_rdcyc();
        for (unsigned i = 0; i < S11_RDPROBE; ++i) acc += (int32_t)s11_rdcyc();
        uint32_t t1 = s11_rdcyc(); cyc[slot++] = t1 - t0;
    }
    for (unsigned i = 0; i < S11_CMPN; ++i) {
        int8_t a = 0, b = 0;
        int rc1 = gpu_q22_requantize_int8_orig((int64_t)gv[i] * uv[i], 0x1p-6f, &a);
        int rc2 = gpu_requantize_silu_q11_times_int16_scale_2m6(gv[i], uv[i], &b);
        if (rc1 || rc2) ++rcbad;
        out_orig[i] = a; out_new[i] = b;
    }
    sink[0] = acc;
    rcerr[0] = rcbad;
}
static void chk(cudaError_t code, const char *where) {
    if (code != cudaSuccess) { fprintf(stderr, "%s: %s\n", where, cudaGetErrorString(code)); exit(2); }
}
template <class T> static T *copy_in(const T *src, size_t n) {
    T *d = nullptr; chk(cudaMalloc(&d, n * sizeof(T)), "malloc");
    chk(cudaMemcpy(d, src, n * sizeof(T), cudaMemcpyHostToDevice), "copy"); return d;
}
static int16_t G[S11_PAIRS], U[S11_PAIRS];
int main(int argc, char **argv) {
    (void)argc; (void)argv;
    for (int i = 0; i < S11_PAIRS; ++i) {
        G[i] = course_silu_q11_q6_lut[i % 2049];
        U[i] = (int16_t)(uint16_t)((unsigned)(i * 2654435761u) >> 16);
    }
    G[0]=0;     U[0]=0;
    G[1]=32767; U[1]=32767;
    G[2]=-32768;U[2]=32767;
    G[3]=-32768;U[3]=-32768;
    G[4]=32767; U[4]=-32768;
    G[5]=-1;    U[5]=32767;
    G[6]=32767; U[6]=1;
    G[7]=-32768;U[7]=1;
    int16_t *dg = copy_in(G, S11_PAIRS), *du = copy_in(U, S11_PAIRS);
    int8_t *d_orig = nullptr, *d_new = nullptr;
    chk(cudaMalloc(&d_orig, S11_CMPN), "malloc orig"); chk(cudaMalloc(&d_new, S11_CMPN), "malloc new");
    uint32_t *dcyc = copy_in((uint32_t *)calloc(S11_NCYC, sizeof(uint32_t)), S11_NCYC);
    int32_t *dsink = copy_in((int32_t *)calloc(1, sizeof(int32_t)), (size_t)1);
    int *drcerr = copy_in((int *)calloc(1, sizeof(int)), (size_t)1);
    micro_kernel<<<1, 1>>>(dg, du, d_orig, d_new, dcyc, dsink, drcerr);
    chk(cudaGetLastError(), "launch"); chk(cudaDeviceSynchronize(), "sync");
    uint32_t cyc[S11_NCYC]; int8_t oa[S11_CMPN], ob[S11_CMPN]; int32_t sink = 0; int rcerr = 0;
    chk(cudaMemcpy(cyc, dcyc, sizeof(cyc), cudaMemcpyDeviceToHost), "read cyc");
    chk(cudaMemcpy(oa, d_orig, S11_CMPN, cudaMemcpyDeviceToHost), "read orig");
    chk(cudaMemcpy(ob, d_new, S11_CMPN, cudaMemcpyDeviceToHost), "read new");
    chk(cudaMemcpy(&sink, dsink, sizeof(int32_t), cudaMemcpyDeviceToHost), "read sink");
    chk(cudaMemcpy(&rcerr, drcerr, sizeof(int), cudaMemcpyDeviceToHost), "read rcerr");
    const char *arms[3] = {"empty", "orig", "new"};
    for (int rep = 0; rep < S11_NREP; ++rep)
        for (int a = 0; a < 3; ++a)
            printf("S11_MICRO rep=%d arm=%s cyc=%u calls=%d\n", rep, arms[a], cyc[rep * 3 + a], S11_NCALL);
    printf("S11_MICRO rdprobe_reads=%d cyc=%u\n", S11_RDPROBE, cyc[S11_NCYC - 1]);
    int mism = 0;
    for (int i = 0; i < S11_CMPN; ++i) if (oa[i] != ob[i]) { if (mism < 5) printf("S11_MICRO_MISMATCH i=%d orig=%d new=%d\n", i, (int)oa[i], (int)ob[i]); ++mism; }
    printf("S11_MICRO_CMP n=%d mismatches=%d rcerr=%d sink=%d\n", S11_CMPN, mism, rcerr, (int)sink);
    fflush(stdout);
    return 0;
}
