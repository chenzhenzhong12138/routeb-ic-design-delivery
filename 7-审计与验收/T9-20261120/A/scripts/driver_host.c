// Host-side transcript driver: same model C, same image bytes, no SoC.
// Purpose: bit-exactness check of the model C between two source variants.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "student_mini_native_nano.h"
#include "student_mini_native_image.h"

#define TENSOR_MAP(X) \
 X(EMBEDDING,EMBEDDING) X(LM_HEAD,LM_HEAD) X(FINAL_NORM,FINAL_NORM) \
 X(ATTN_NORM,ATTENTION_NORM) X(MOE_NORM,MOE_NORM) \
 X(Q_NOPE,ATTENTION_Q_NOPE) X(Q_PE,ATTENTION_Q_PE) X(INDEX_Q,ATTENTION_INDEX_Q) \
 X(CKV,ATTENTION_CKV) X(KPE,ATTENTION_KPE) X(INDEX_K,ATTENTION_INDEX_K) \
 X(ATTN_OUT,ATTENTION_OUT) X(ROUTER,ROUTER) X(GATE,GATE) X(UP,UP) X(DOWN,DOWN) \
 X(SHARED_GATE,SHARED_GATE) X(SHARED_UP,SHARED_UP) X(SHARED_DOWN,SHARED_DOWN)

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s image.bin\n", argv[0]); return 2; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("image"); return 2; }
    fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
    uint8_t *image = calloc(1, (size_t)n + 4096);
    if (fread(image, 1, (size_t)n, f) != (size_t)n) { fprintf(stderr, "short read\n"); return 2; }
    fclose(f);

    mini_native_model model;
    const float *scales = (const float *)(image + COURSE_NANO_SEGMENT_SCALES_FP32_OFFSET);
#define LOAD(ID,NAME) model.weight[MINI_##ID]=(const int8_t *)(image+COURSE_NANO_SEGMENT_WEIGHT_##NAME##_OFFSET); model.scale[MINI_##ID]=scales[COURSE_NANO_SCALE_##NAME##_INDEX];
    TENSOR_MAP(LOAD)
#undef LOAD

    static mini_native_result result;
    memset(&result, 0, sizeof result);
    // NULL backend == scalar attention/expert path (same C the target runs).
    printf("HOST_NANO_BEGIN prompt_tokens=%u image_bytes=%ld\n", COURSE_NANO_PROMPT_TOKENS, n);
    int status = mini_native_generate(&model,
        (const uint32_t *)(image + COURSE_NANO_SEGMENT_PROMPT_TOKENS_U32_OFFSET),
        COURSE_NANO_PROMPT_TOKENS, 0, &result);
    printf("HOST_NANO status=%d count=%u p1=%u p2=%u p3=%u\n", status, result.count,
        result.p1_calls, result.p2_calls, result.p3_calls);
    if (status || result.count > 12) return 1;
    for (unsigned step = 0; step < result.count; ++step) {
        printf("TOKEN step=%u token=%lu hidden=", step, (unsigned long)result.tokens[step]);
        for (unsigned j = 0; j < 16; ++j) printf("%s%04x", j ? "," : "", result.final_hidden[step][j]);
        printf(" logits=");
        for (unsigned j = 0; j < 256; ++j) printf("%s%04x", j ? "," : "", result.logits[step][j]);
        printf("\n");
    }
    printf("HOST_NANO_COMPLETE count=%u\n", result.count);
    return 0;
}
