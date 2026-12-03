#!/usr/bin/env python3
"""S1-T-C r2: instrumented copies (line-number edits, asserted)."""
import os, sys, hashlib
REPO='/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
W=REPO+'/7-审计与验收/T11-20261121/S1/work'
TC=REPO+'/7-审计与验收/T11-20261121/S1/T-C'
SRC=W+'/build/V0/course/software/student_mini_native_nano.c'
WANT='3d45d0a4587ebcc0489f97835dd874781648d9c4561bbe0e044ad8e197cbd1e6'
EDITS=[[6,"a","#include \"tc_probe.h\"",["empty","passA","passB"]],[26,"a","    TC_E(14);",["passA","passB"]],[34,"b","    TC_X(14);",["passA","passB"]],[47,"a","    TC_E(12);",["passA","passB"]],[52,"a","    TC_X(12);",["passA","passB"]],[54,"a","    TC_E(13);",["passA","passB"]],[69,"a","    TC_X(13);",["passA","passB"]],[39,"a","    TC_E(tck_mm(id));",["passA","passB"]],[45,"a","    TC_X(tck_mm(id));",["passA","passB"]],[77,"a","    TC_E(prefill?18:19);",["passB"]],[115,"a","    TC_X(prefill?18:19);",["passB"]],[81,"a","            TC_E(24);",["passA"]],[84,"a","            TC_X(24);",["passA"]],[99,"a","            TC_E(26);",["passA"]],[109,"a","            TC_X(26);",["passA"]],[111,"a","            TC_E(24);",["passA"]],[113,"a","            TC_X(24);",["passA"]],[122,"a","    TC_E(15+(int)expert);",["passB"]],[142,"a","    TC_X(15+(int)expert);",["passB"]],[128,"a","        TC_E(22);",["passA"]],[133,"a","        TC_X(22);",["passA"]],[133,"a","        TC_E(21);",["passA"]],[136,"a","        TC_X(21);",["passA"]],[138,"a","        TC_E(23);",["passA"]],[141,"a","        TC_X(23);",["passA"]],[164,"a","        TC_E(20);",["passB"]],[166,"a","        TC_X(20);",["passB"]],[167,"a","            TC_E(20);",["passB"]],[168,"a","            TC_X(20);",["passB"]],[168,"a","            TC_E(11);",["passA","passB"]],[169,"a","            TC_X(11);",["passA","passB"]],[183,"a","        TC_E(20);",["passB"]],[184,"a","        TC_X(20);",["passB"]],[185,"a","        TC_E(20);",["passB"]],[186,"a","        TC_X(20);",["passB"]],[188,"a","            TC_E(20);",["passB"]],[189,"a","            TC_X(20);",["passB"]],[190,"a","            TC_E(20);",["passB"]],[190,"a","            TC_E(25);",["passA"]],[191,"a","            TC_X(20);",["passB"]],[191,"a","            TC_X(25);",["passA"]],[193,"a","        TC_E(7);",["passB"]],[194,"a","        TC_X(7);",["passB"]],[197,"a","            TC_E(20);",["passB"]],[197,"a","            TC_E(25);",["passA"]],[198,"a","            TC_X(20);",["passB"]],[198,"a","            TC_X(25);",["passA"]],[202,"a","        TC_E(10);",["passA","passB"]],[209,"a","        TC_X(10);",["passA","passB"]],[209,"a","        TC_E(20);",["passB"]],[210,"a","        TC_X(20);",["passB"]],[147,"a","    TC_E(28);",["passB"]],[162,"a","    TC_X(28);",["passB"]],[163,"a","    TC_OUT_B();",["passB"]],[147,"a","    TC_E(30);",["empty"]],[212,"a","    TC_X(30); tc_dump(); TC_E(27); TC_X(27); printf(\"PROBE_TC4 dump=%lu\\n\",(unsigned long)tc_cnt[27]); tc_bench();",["empty"]],[212,"a","    TC_E(27); tc_dump(); TC_X(27); printf(\"PROBE_TC4 dump=%lu\\n\",(unsigned long)tc_cnt[27]);",["passA"]],[212,"a","    TC_OUT_E(); TC_E(27); tc_dump(); TC_X(27); printf(\"PROBE_TC4 dump=%lu outer=%lu\\n\",(unsigned long)tc_cnt[27],(unsigned long)tc_outer);",["passB"]]]
EXP={26:'static float quantize',34:'return s;',39:'float s=quantize(x,in,a)',45:'    }',47:'static void norm',
 52:'y[j]=rounded((x[j]/root)',54:'static void rope',69:'    }',70:'}',77:'if(!rows',81:'for(unsigned t=0;t<visible',
 84:'for(unsigned j=0;j<8;++j) a+=',99:'course_int32_scale_to_q5_11(a,score_scale,&score)',109:'            }',
 111:'for(unsigned j=0;j<8;++j) {',113:'output[row*8+j]=course_bf16_rne_bits',115:'    }',116:'return 0;',
 122:'if(expert>2) return -1;',128:'for(unsigned j=0;j<16;++j) {',133:'        }',136:'course_q22_requantize_int8',
 138:'for(unsigned j=0;j<16;++j) {',141:'out[j]=course_bf16_rne_bits',142:'    }',143:'return 0;',
 146:'int mini_native_generate',147:'unsigned prompt_count',162:'result->workspace.attended',163:'unsigned length=0;',
 164:'for(unsigned step=0;step<12;++step)',165:'unsigned rows=step ? 1 : prompt_count',166:'length+=rows;',
 167:'for(unsigned row=0;row<rows;++row)',168:'unsigned token=step ?',169:'MINI_EMBEDDING][token*16+j]',
 183:'float iqs=quantize',184:'float score=clamp',185:'if(attention(user,step==0',186:'if(step) ++result->p2_calls;',
 187:'for(unsigned row=0;row<rows;++row) {',188:'float value[8], projected[16], router[2];',189:'value[j]=bf(attended[row][j]);',
 190:'matmul(m,MINI_ATTN_OUT',191:'hidden[row][j]=rounded(hidden[row][j]+projected[j])',193:'matmul(m,MINI_ROUTER',
 194:'unsigned expert=router[1]>router[0]',197:'result->p3_calls+=2;',198:'hidden[row][j]=rounded(hidden[row][j]+(bf(routed[j])',
 202:'matmul(m,MINI_LM_HEAD',203:'unsigned best=0;',209:'result->tokens[result->count++]=best;',210:'backend->step_complete',
 212:'    }',213:'    return 0;'}
raw=open(SRC,encoding='utf-8').read()
assert hashlib.sha256(raw.encode()).hexdigest()==WANT, 'source sha mismatch'
lines=raw.split('\n')
for ln,sub in EXP.items():
    assert sub in lines[ln-1], (ln, sub, lines[ln-1])
for build in ['empty','passA','passB']:
    idx={}
    for (ln,pos,txt,bs) in EDITS:
        if build in bs: idx.setdefault((ln,pos),[]).append(txt)
    out=list(lines)
    for (ln,pos) in sorted(idx, key=lambda x:(-x[0], x[1])):
        at = ln if pos=='a' else ln-1
        out[at:at]=list(idx[(ln,pos)])
    body='\n'.join(out)
    d=TC+'/instr/'+build
    os.makedirs(d,exist_ok=True)
    open(d+'/student_mini_native_nano.c','w',newline='\n').write(body)
    hdr=open(TC+'/tools/tc_probe.h',encoding='utf-8').read().replace('TC_BUILD_UNSET','"%s"'%build)
    open(d+'/tc_probe.h','w',newline='\n').write(hdr)
    print(build, len(body), hashlib.sha256(body.encode()).hexdigest())
