// TC probe runtime (S1-T-C). Read-only mcycle instrumentation; no computation changed.
#ifndef TC_PROBE_H
#define TC_PROBE_H
#include <stdint.h>
#include <stdio.h>
#define TC_NP 32
static uint32_t tc_t0[TC_NP];
static uint64_t tc_cnt[TC_NP];
static uint32_t tc_calls[TC_NP];
static uint32_t tc_depth, tc_overlap;
static char tc_buf[1400]; static int tc_len;
static uint32_t tc_o0, tc_outer;
#define TC_OUT_B() (tc_o0=tc_rdc())
#define TC_OUT_E() (tc_outer=tc_rdc()-tc_o0)
static inline uint32_t tc_rdc(void){ uint32_t v; __asm__ volatile("rdcycle %0" : "=r"(v)); return v; }
static inline int tck_mm(unsigned id){
    if(id==MINI_CKV) return 0;
    if(id==MINI_KPE) return 1;
    if(id==MINI_INDEX_K) return 2;
    if(id==MINI_Q_NOPE) return 3;
    if(id==MINI_Q_PE) return 4;
    if(id==MINI_INDEX_Q) return 5;
    if(id==MINI_ATTN_OUT) return 6;
    if(id==MINI_ROUTER) return 7;
    if(id==MINI_LM_HEAD) return 8;
    return 27;
}
#define TC_E(k) do{ if(tc_depth) ++tc_overlap; tc_depth=1; tc_t0[(int)(k)]=tc_rdc(); }while(0)
#define TC_X(k) do{ uint32_t _tc=tc_rdc(); int _k=(int)(k); tc_cnt[_k]+=(uint64_t)(_tc-tc_t0[_k]); ++tc_calls[_k]; tc_depth=0; }while(0)
static void tc_pu(uint64_t v){ char t[24]; int n=0; if(!v) t[n++]='0'; while(v){ t[n++]=(char)('0'+(int)(v%10)); v/=10; } while(n) tc_buf[tc_len++]=t[--n]; }
static void tc_dump(void){
    tc_len=0; tc_buf[tc_len++]='#';
    for(int k=0;k<TC_NP;++k){ tc_pu((uint64_t)k); tc_buf[tc_len++]=':'; tc_pu(tc_cnt[k]);
        tc_buf[tc_len++]='/'; tc_pu((uint64_t)tc_calls[k]); tc_buf[tc_len++]=' '; }
    tc_buf[tc_len++]='o'; tc_buf[tc_len++]='v'; tc_buf[tc_len++]='=';
    tc_pu((uint64_t)tc_overlap); tc_buf[tc_len]=0;
    printf("PROBE_TC2 %s\n", tc_buf);
    if(tc_overlap) printf("STUDENT_NATIVE_PROBE_OVERLAP count=%lu\n",(unsigned long)tc_overlap);
}
static inline void tc_bench(void){
    uint32_t t0=tc_rdc(); for(int i=0;i<256;++i){ TC_E(29); TC_X(29); } uint32_t t1=tc_rdc();
    printf("PROBE_TC5 bench_pairs=256 cycles=%lu\n",(unsigned long)(t1-t0));
}
#endif
