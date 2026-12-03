/* S11G-A A/host-diff：固定 scale 0x1p-6 重新量化的主机穷举差分。
 * 原实现逐字复制自 S9 冻结源码 port1_q02.cu：gpu_signed_magnitude_i64 L58-63、
 * gpu_round_even_u64 L72-89、course_gpu_q22_requantize_int8 L150-175。
 * 候选实现逐字同候选源新增 helper。
 * 穷举域：silu LUT 全部 2049 个可达 g × 全部 65536 个 int16 u = 134,283,264 组。
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/student-mini-v1-cpu-gpu/sources/software/include/numeric_luts.h"

__attribute__((noinline)) static uint64_t gpu_signed_magnitude_i64(int64_t value) {
    uint64_t raw = (uint64_t)value;
    uint64_t sign_mask = UINT64_C(0) - (raw >> 63);
    return (uint64_t)((raw ^ sign_mask) - sign_mask);
}
__attribute__((noinline)) static uint64_t gpu_round_even_u64(uint64_t numerator, uint64_t denominator) {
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
static uint32_t gpu_float_bits(float value) { union { float f; uint32_t u; } bits = {value}; return bits.u; }
static int orig_requantize(int64_t value_q22, float scale, int8_t *result) {
    if (!result) return -1;
    uint32_t bits = gpu_float_bits(scale);
    if ((bits & 0x7f800000u) == 0x7f800000u || !(bits & 0x7fffffffu) ||
        scale < 0x1p-16f || scale > 0x1p16f) return -2;
    if (value_q22 < -INT64_C(140737488355328) || value_q22 > INT64_C(140737488355327)) return -3;
    int exponent = (int)((bits >> 23) & 0xffu);
    uint64_t significand = UINT64_C(0x800000) | (bits & 0x7fffffu);
    uint64_t magnitude = gpu_signed_magnitude_i64(value_q22);
    int shift = 128 - exponent;
    uint64_t numerator;
    if (shift >= 0) {
        if (magnitude > (UINT64_MAX >> shift)) { *result = value_q22 < 0 ? INT8_MIN : INT8_MAX; return 0; }
        numerator = magnitude << shift;
    } else numerator = magnitude >> -shift;
    uint64_t rounded = gpu_round_even_u64(numerator, significand);
    if (value_q22 < 0) *result = rounded >= 128u ? INT8_MIN : (int8_t)-(int32_t)rounded;
    else *result = rounded >= 127u ? INT8_MAX : (int8_t)rounded;
    return 0;
}
/* 候选实现：逐字同候选源新增 helper */
static int new_requantize(int16_t silu_q11, int16_t operand_q5_11, int8_t *result) {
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
/* 独立参照：128 位直接算 RNE(mag/2^16) 再按原符号/饱和规则落地 */
static void ref_requantize(int64_t product, int8_t *out) {
    __int128 mag = product < 0 ? -(__int128)product : (__int128)product;
    __int128 q = mag >> 16, r = mag & 0xffff;
    if (r > 0x8000 || (r == 0x8000 && (q & 1))) ++q;
    if (product < 0) *out = q >= 128 ? INT8_MIN : (int8_t)-(int)q;
    else *out = q >= 127 ? INT8_MAX : (int8_t)(int)q;
}
struct bcase { long long product; int expected; const char *note; };

int main(void) {
    static const struct bcase bc[] = {
        {0LL, 0, "zero"},
        {32767LL, 0, "just below 0.5 lsb"},
        {32768LL, 0, "exactly half q=0 even"},
        {32769LL, 1, "just above half"},
        {65535LL, 1, "just below 1.0"},
        {65536LL, 1, "exactly 1.0"},
        {65538LL, 1, "just above 1.0 (6*10923)"},
        {98303LL, 1, "just below 1.5"},
        {98304LL, 2, "exactly 1.5 ties to even 2"},
        {98305LL, 2, "just above 1.5"},
        {8323072LL, 127, "127.0 exact"},
        {8355840LL, 127, "127.5 ties 128 sat 127"},
        {8388096LL, 127, "just below 128 (512*16383)"},
        {8388608LL, 127, "128.0 sat 127"},
        {-32768LL, 0, "neg half even 0"},
        {-32769LL, -1, "neg just above half"},
        {-65535LL, -1, "neg just below 1"},
        {-65536LL, -1, "neg exactly 1"},
        {-65538LL, -1, "neg just above 1"},
        {-98304LL, -2, "neg 1.5 ties -2"},
        {-8323072LL, -127, "neg 127 exact"},
        {-8355840LL, -128, "neg 127.5 sat INT8_MIN"},
        {-8388608LL, -128, "neg 128 sat INT8_MIN"},
        {1073676289LL, 127, "32767*32767"},
        {-1073709056LL, -128, "(-32768)*32767"},
        {1073741824LL, 127, "(-32768)*(-32768)=2^30"},
    };
    const int nbc = (int)(sizeof(bc)/sizeof(bc[0]));
    int bc_fail = 0;
    printf("S11_HOSTDIFF_BOUNDARY_BEGIN n=%d\n", nbc);
    for (int i = 0; i < nbc; ++i) {
        long long P = bc[i].product;
        int g = 0, u = 0, found = 0;
        if (P == 0) { g = 0; u = 0; found = 1; }
        else {
            for (long long t = 1; t <= 32768 && !found; ++t) {
                if (P % t) continue;
                long long other = P / t;
                if (other >= -32768 && other <= 32767) { g = (int)t; u = (int)other; found = 1; }
                else if (-other >= -32768 && -other <= 32767) { g = (int)(-t); u = (int)(-other); found = 1; }
            }
        }
        int8_t o = 0, n = 0, rf = 0;
        int rco = orig_requantize((int64_t)g * u, 0x1p-6f, &o);
        int rcn = new_requantize((int16_t)g, (int16_t)u, &n);
        ref_requantize((int64_t)g * u, &rf);
        int prod_ok = ((long long)g * u == P);
        int ok = prod_ok && (o == n) && (n == rf) && (n == bc[i].expected) && rco == 0 && rcn == 0;
        if (!ok) ++bc_fail;
        printf("BC i=%02d product=%lld g=%d u=%d orig=%d new=%d ref=%d exp=%d rc=%d/%d %s %s\n",
               i, P, g, u, (int)o, (int)n, (int)rf, bc[i].expected, rco, rcn,
               ok ? "OK" : "MISMATCH", bc[i].note);
        if (!found) printf("BC_NOTE i=%d product=%lld cannot factor into int16 x int16\n", i, P);
    }
    printf("S11_HOSTDIFF_BOUNDARY_END fail=%d\n", bc_fail);

    unsigned long long total = 0, mism = 0, rc3 = 0, rc3n = 0, neg = 0, sp = 0, sn = 0;
    for (int gi = 0; gi < 2049; ++gi) {
        int g = (int)course_silu_q11_q6_lut[gi];
        for (int ui = -32768; ui <= 32767; ++ui) {
            int8_t o = 0, n = 0;
            int rc = orig_requantize((int64_t)g * (int16_t)ui, 0x1p-6f, &o);
            int rcn = new_requantize((int16_t)g, (int16_t)ui, &n);
            ++total;
            if (rc == -3) ++rc3;
            if (rcn == -3) ++rc3n;
            if (o != n || rc != rcn) {
                if (mism < 5) printf("MISMATCH g=%d u=%d orig=%d new=%d rc=%d/%d\n", g, ui, (int)o, (int)n, rc, rcn);
                ++mism;
            }
            if (o < 0) ++neg;
            if (o == 127) ++sp;
            if (o == -128) ++sn;
        }
    }
    printf("S11_HOSTDIFF_TOTAL groups=%llu mismatches=%llu\n", total, mism);
    printf("S11_HOSTDIFF_RC orig_minus3=%llu new_minus3=%llu\n", rc3, rc3n);
    printf("S11_HOSTDIFF_DIST neg=%llu sat127=%llu satm128=%llu\n", neg, sp, sn);
    printf("S11_HOSTDIFF_LUT_RANGE min=%d max=%d\n", (int)course_silu_q11_q6_lut[0], (int)course_silu_q11_q6_lut[2048]);
    printf("S11_HOSTDIFF_VERDICT %s\n", (mism == 0 && bc_fail == 0 && total == 134283264ULL) ? "PASS" : "FAIL");
    return (mism == 0 && bc_fail == 0 && total == 134283264ULL) ? 0 : 1;
}
