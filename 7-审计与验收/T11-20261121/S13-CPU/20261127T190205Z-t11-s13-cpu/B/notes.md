# S13-B · 候选补丁说明（未编译 · 未测量）

```
task_id: S13-B    round: 0    status: static-only-unmeasured
compiled: false    measured: false
父版: source/M0_combined_nano.c  sha256 c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0 (270 行, 12413 B)
候选: src/candidate/M0_candidate.c sha256 8054299774836b01e247a03e80a81ce82c21436d35414147cfc6890444ad1d7a (318 行, 16141 B)
补丁: src/candidate/candidate.diff   4 hunks / 91 行
```

## 0 未编译、未运行声明（先说最要紧的）

**本补丁没有编译过，也没有运行过。**原因见 `EV/A/preflight.md` 与 `profile.md §12 R1`：本机 WSL 被沙箱拒绝（`wsl.exe` → Wsl/E_ACCESSDENIED，退出码 -1，两会话三次复核），Windows 侧没有 riscv64-unknown-elf-gcc / objdump / make / perl，`bin/Vsim` 是 Linux ELF64。**任务书要求"自证"，我做到的是**：源级逐 hunk 的结构自查 + 括号/参数守恒 + 调用点计数对比 + diff 可还原候选（机器校验通过）。**没做到的是**：编译、跑 q02/q06、逐位 digest。

**下一轮第一件事**：在有 WSL 的会话里按 `B/resume.md` 三步走，先编译，再跑 q02/q06，先看 digest 是否仍为 `324c7cb8…` / `88953f84…`。

## 1 逐 hunk 说明（4 个 hunk，每个都是独立可删的语义单元）

### hunk 1 / M4 · norm 权重常量表（父版第 91 行 → 候选第 91 行起）

- **改了什么**：把 `y[j]=rounded((x[j]/root)*((float)m->weight[id][j]*m->scale[id]))` 里的常量部分 `(float)weight[id][j]*scale[id]` 提到一张 `static float tbl[3][16]`（3 个槽），首次按 id 算出、之后直接取；**槽位按具名 id 映射**——`MINI_FINAL_NORM`→0、`MINI_ATTN_NORM`→1、`MINI_MOE_NORM`→2，三个 norm 调用点**全部命中表**；其它 id 走父版原式兜底，不写表、不越界（round1 修复 D1：round0 的旧守卫（`id<3` 范围判断）因枚举顺序是 `EMBEDDING=0, LM_HEAD=1, FINAL_NORM=2, ATTN_NORM=3, MOE_NORM=4` 而只让 final_norm 命中）。
- **为什么位一致**：三点，(a) 表项只由 `id` 与模型决定，模型在整会话内不变；(b) float 乘法是确定性的，文件头第 3 行明确要求不开 fast-math / 不收缩，同一对操作数、同一顺序 ⇒ 同一 bit 结果；(c) 外层 `(x[j]/root)*tbl` 与父版 `(x[j]/root)*(w*s)` 的操作数与乘序完全相同，没有重结合。
- **预期收益**：`estimate.csv` 的 M4 行——q02 省 288 次 int8→float + 288 次乘，q06 省 848 + 848；**周期未定**（单价不可搬运）。
- **已知风险**：① 表是 `static`，跨 `mini_native_generate` 多次调用也不会重算——若上层换模型而 id 不变，表会陈旧；本会话内模型固定，但这是**语义前提**，要写进判据。② 非三个 norm 的 id 走兜底原式，保证越界不写表；表槽用 id→slot 的三元条件，不依赖枚举前缀。

### hunk 2 / M1 · KV 与 index_cache 增量量化（父版第 236–237 行 → 候选第 248 行起）

- **改了什么**：文件级 `static` 保存 `kv_peak / ikv_peak / kv_s / ikv_s / kv_done`；每 step 只在新增行 `[start,length)` 上扫峰值：新增峰值 <= 旧峰值 → 量化标量不变 → **只量化新增行**（复用旧 `kv_s`），旧行 int8 原样保留；否则 **全量重量化**（与父版同一句 `quantize(...)`）。`start==0`（step 0，prompt 行全是新增行）时先清状态，必走全量路径。
- **为什么位一致**：(a) 旧行在后续 step 不再被写——227/228 只写 `start+row`，229 只改该行的 `+8..+11`，所以前缀元素不变、全量峰值单调不减；(b) 新增峰值 <= 旧峰值 ⇒ `peak` 不变 ⇒ `s=peak?clamp(peak/127.0f):1.0f` 不变 ⇒ 每个旧元素的 `rne_float(x[i]/s)` 输入相同、结果相同；(c) 增量分支的循环体是**逐字符照抄** `quantize` 第 38/39 行（同 `rne_float`、同饱和比较、同 `int8_t` 强转），只是下标范围缩到新增行；(d) 用 `float` 相等语义比较（`kvnp>kv_peak`），**没有加任何容差**。
- **预期收益**：`estimate.csv` 的 M1 行——q02 省 300 元素、q06 省 3100 元素；`[推算]` q02 104,183.8–208,367.7、q06 1,076,566.3–2,153,132.6 周期。
- **已知风险**（这条最需要下一轮先证）：若每步新增行的峰值都超过旧峰值，每步都走全量路径，**收益为 0** 且多付一次新增行峰值扫描。下一轮第一次跑就打印"本步是否走全量路径"。

### hunk 3 / M2 · 复用 router 的量化输入（父版第 249–251 行 → 候选第 290 行起）

- **改了什么**：先 `quantize(normalized[row],16,activation)`，再用 `matmul_q(m,MINI_ROUTER,activation,s,16,2,0,router)` 复用同一 `a` 与同一 `s`；原来那句 `matmul` 及其内部第 67 行的量化消失一次。
- **为什么位一致**：(a) 两处量化的输入是**同一个** `normalized[row]`、n 同为 16，`quantize` 是纯函数 ⇒ 同一个 `int8 a[16]` 与同一个 `s`；(b) `matmul_q` 里 `s=as*m->scale[id]` 与父版 `quantize(...)*m->scale[id]` 是**同一乘序**（都只有一次乘，无重结合）；(c) int32 累加序列、`rounded((float)acc*s)` 与父版逐字相同。
- **预期收益**：q02 省 112 元素、q06 省 336 元素；`[推算]` q02 38,895.3–77,790.6、q06 116,685.9–233,371.8 周期。
- **已知风险**：`router` 与 `expert` 的计算顺序变了（先量化后算 router），但 `expert` 仍由 router 结果决定，且 quantize 不依赖 router —— 无数据依赖风险。

### hunk 4 / M3 · 去掉 logits 的第二次 bf16（父版第 262 行 → 候选第 306 行起）

- **改了什么**：`result->logits[step][j]=course_bf16_rne_bits(logits[j]);` → 用 `memcpy` 取出 `logits[j]` 的高 16 位写入（同一 `uint16_t` 字段）。
- **为什么位一致**：`logits[j]` 由 `matmul` 第 82 行的 `rounded()` 写出，而 `rounded(x)=bf(course_bf16_rne_bits(x))`、`bf(u)` 的位型是 `u<<16` ⇒ 值已是 bf16 可表示数（低 16 位尾数为 0）；对已可表示的尾数再做一次 RNE 是恒等 ⇒ 高 16 位 = `course_bf16_rne_bits(logits[j])`。argmax 比较的对象仍是 `logits[j]`，未动。
- **任务书字面形式我改了，必须说明**：任务书写的是 `result->logits[step][j] = logits[j];`。若该字段是 `uint16_t`（从第 262 行把 `course_bf16_rne_bits` 的返回值直接赋进去看，只能是整型），这就是一次 **float→uint16_t 的数值转换**（截断取整），不是位重解释，数值语义会变。所以我按"不改数值语义"的硬要求实现了**位提取**形式。
- **预期收益**：q02 少 1024 次、q06 少 2816 次 `course_bf16_rne_bits` 调用；**周期未定**（V0 分解无该函数独立块，单价不可搬运）。
- **已知风险**：① 位提取（`memcpy` 到 `uint32_t` 再 `>>16`）在 tester 眼里算不算"同一运算"，是本包唯一可能被判 U4 的点；**若判 FAIL，只删这一个 hunk**，M1/M2/M4 不受任何影响。② `-0.0f` 的符号位会随位提取保留（`course_bf16_rne_bits` 若对 -0 归一化则会不同）——logits 实际取 0 的概率与影响本包未测，**这是需要下一轮实测覆盖的边角**.

## 1.1 头文件里三个 norm id 的原文（round1 · D1 举证）

来源 `student-mini-v1-cpu-gpu/sources/software/include/student_mini_native_nano.h` 第 7–12 行：

```c
enum mini_tensor {
    MINI_EMBEDDING, MINI_LM_HEAD, MINI_FINAL_NORM, MINI_ATTN_NORM, MINI_MOE_NORM,
    MINI_Q_NOPE, MINI_Q_PE, MINI_INDEX_Q, MINI_CKV, MINI_KPE, MINI_INDEX_K,
    MINI_ATTN_OUT, MINI_ROUTER, MINI_GATE, MINI_UP, MINI_DOWN,
    MINI_SHARED_GATE, MINI_SHARED_UP, MINI_SHARED_DOWN, MINI_TENSOR_COUNT
};
```

枚举顺序 `MINI_EMBEDDING=0, MINI_LM_HEAD=1, MINI_FINAL_NORM=2, MINI_ATTN_NORM=3, MINI_MOE_NORM=4`
（共 19 个张量，`MINI_TENSOR_COUNT=19`）。norm 的三处调用：第 225 行 `MINI_ATTN_NORM`(3)、
第 248 行 `MINI_MOE_NORM`(4)、第 257 行 `MINI_FINAL_NORM`(2) —— 三者现在**都命中表槽**。

## 2 数值运算面自查（不替代编译）

| 检查 | 结果 |
|---|---|
| diff 能无损还原候选 | **是**（本包用 `@@` 偏移逐 hunk 重放，重放结果与候选文件逐字节相等） |
| 花括号守恒 | 父版 56/56 → 候选 56/56 |
| 圆括号守恒 | 父版 214/214 → 候选 241/241（新增注释与代码自身配平） |
| `quantize(` 调用点 | 8 → 8（M1 未删调用，只缩小范围；M2 删的是 `matmul` 内部那一次） |
| `matmul(`/`matmul_q(` | 4/7 → 3/8（M2 把一次 `matmul` 换成 `matmul_q`） |
| `course_bf16_rne_bits(` | 6 → 5（M3 去掉一处） |
| `rounded(` / `norm(` / `rope(` | 9/4/3 → 10/4/3（`rounded` 多的一处是 M4 兜底分支原式，与原式相同） |
| 有无新增浮点**表达式** | M1 峰值扫描与增量循环体、M4 表项计算，**三处都逐字符照抄父版同式**（`x[i]<0 ? -x[i] : x[i]` / `rne_float(x[i]/s)` / `(float)w*s`）；无新增常量、无重结合 |

### 行号口径（round1 · D5）

- 函数行号一律取**函数定义行到右花括号行**：`rope` 在 M0 源为 **93–109**（106–107 行为函数体末两行，109 为右花括号），在 V0 源为 **54–70**。
- round0 曾把 V0 写成 54–69（69 是内层 `}`），`B/cost-model.md` §2 表已改为 54–70；`B/counts.csv` 不含行号列，无需同步。
- 摘录行号为各自文件行号，父版与候选不可混用。

### hunk 前后各 10 行（父版 → 候选，行号为各自文件行号）

**M4（父版 81–101）**
```
  81|         }
  82|         y[j]=rounded((float)acc*s);
  83|     }
  84| }
  85| 
  86| static void norm(const mini_native_model *m, unsigned id, const float *x, float *y) {
  87|     float sum=0;
  88|     for(unsigned j=0;j<16;++j) sum+=x[j]*x[j];
  89|     float target=sum/16.0f+0.000001f, root=target>1.0f ? target : 1.0f;
  90|     for(unsigned j=0;j<12;++j) root=0.5f*(root+target/root);
  91|     for(unsigned j=0;j<16;++j) y[j]=rounded((x[j]/root)*((float)m->weight[id][j]*m->scale[id]));
  92| }
  93| static void rope(float *x, unsigned position) {
  94|     for(unsigned pair=0;pair<2;++pair) {
  95|         float a=(float)position*(pair ? 0.01f : 1.0f);
  96|         while(a>3.14159265358979323846f) a-=6.28318530717958647692f;
  97|         float a2=a*a;
  98|         float s=-0.0000000250521084f;
  99|         s=0.0000027557319224f+a2*s; s=-0.0001984126984127f+a2*s;
 100|         s=0.0083333333333333f+a2*s; s=-0.1666666666666667f+a2*s;
 101|         s=a*(1.0f+a2*s);
```
**M4（候选 81–113）**
```
  81|         }
  82|         y[j]=rounded((float)acc*s);
  83|     }
  84| }
  85| 
  86| static void norm(const mini_native_model *m, unsigned id, const float *x, float *y) {
  87|     float sum=0;
  88|     for(unsigned j=0;j<16;++j) sum+=x[j]*x[j];
  89|     float target=sum/16.0f+0.000001f, root=target>1.0f ? target : 1.0f;
  90|     for(unsigned j=0;j<12;++j) root=0.5f*(root+target/root);
  91|     {   /* M4 · norm 权重常量表（父版 91 行）。位一致依据：int8 权重乘 scale 的乘积只由 id 与模型决定，
  92|            首次按 id 算好后直接取用；float 乘法确定性、文件头要求不开 fast-math 与 FP 收缩，同一对操作数同一顺序 ⇒ 逐位相同。
  93|            表槽按**具名 id**映射（MINI_FINAL_NORM=2 / MINI_ATTN_NORM=3 / MINI_MOE_NORM=4），三种 norm 调用点全部命中；
  94|            其它 id 走父版原式兜底，不写表、不越界。 */
  95|         static float tbl[3][16]; static unsigned have[3];
  96|         int slot = id==MINI_FINAL_NORM ? 0 : id==MINI_ATTN_NORM ? 1 : id==MINI_MOE_NORM ? 2 : -1;
  97|         if(slot>=0) {
  98|             if(!have[slot]) { for(unsigned j=0;j<16;++j) tbl[slot][j]=(float)m->weight[id][j]*m->scale[id]; have[slot]=1; }
  99|             for(unsigned j=0;j<16;++j) y[j]=rounded((x[j]/root)*tbl[slot][j]);
 100|         } else {
 101|             for(unsigned j=0;j<16;++j) y[j]=rounded((x[j]/root)*((float)m->weight[id][j]*m->scale[id]));
 102|         }
 103|     }
 104| }
 105| static void rope(float *x, unsigned position) {
 106|     for(unsigned pair=0;pair<2;++pair) {
 107|         float a=(float)position*(pair ? 0.01f : 1.0f);
 108|         while(a>3.14159265358979323846f) a-=6.28318530717958647692f;
 109|         float a2=a*a;
 110|         float s=-0.0000000250521084f;
 111|         s=0.0000027557319224f+a2*s; s=-0.0001984126984127f+a2*s;
 112|         s=0.0083333333333333f+a2*s; s=-0.1666666666666667f+a2*s;
 113|         s=a*(1.0f+a2*s);
```
**M1（父版 226–246）**
```
 226|             int8_t actq[16]; float acts=quantize(normalized[row],16,actq);
 227|             matmul_q(m,MINI_CKV,actq,acts,16,8,0,cache[start+row]);
 228|             matmul_q(m,MINI_KPE,actq,acts,16,4,0,cache[start+row]+8);
 229|             rope(cache[start+row]+8,start+row);
 230|             matmul_q(m,MINI_INDEX_K,actq,acts,16,8,0,index_cache[start+row]);
 231|             matmul_q(m,MINI_Q_NOPE,actq,acts,16,8,0,queries[row]);
 232|             matmul_q(m,MINI_Q_PE,actq,acts,16,4,0,queries[row]+8);
 233|             rope(queries[row]+8,start+row);
 234|             matmul_q(m,MINI_INDEX_Q,actq,acts,16,8,0,index_queries[row]);
 235|         }
 236|         float ks=quantize(&cache[0][0],length*12,&ki[0][0]);
 237|         float iks=quantize(&index_cache[0][0],length*8,&iki[0][0]);
 238|         float qs=quantize(&queries[0][0],rows*12,&qi[0][0]);
 239|         float iqs=quantize(&index_queries[0][0],rows*8,&iqi[0][0]);
 240|         float score=clamp((qs*ks)/3.4641016151377544f), index=clamp(iqs*iks);
 241|         if(attention(user,step==0,rows,length,&qi[0][0],&ki[0][0],&iqi[0][0],&iki[0][0],score,index,ks,&attended[0][0])) return -2;
 242|         if(step) ++result->p2_calls; else ++result->p1_calls;
 243|         for(unsigned row=0;row<rows;++row) {
 244|             float value[8], projected[16], router[2]; int8_t activation[16]; uint16_t routed[16], shared[16];
 245|             for(unsigned j=0;j<8;++j) value[j]=bf(attended[row][j]);
 246|             matmul(m,MINI_ATTN_OUT,value,8,16,0,projected);
```
**M1（候选 238–288）**
```
 238|             int8_t actq[16]; float acts=quantize(normalized[row],16,actq);
 239|             matmul_q(m,MINI_CKV,actq,acts,16,8,0,cache[start+row]);
 240|             matmul_q(m,MINI_KPE,actq,acts,16,4,0,cache[start+row]+8);
 241|             rope(cache[start+row]+8,start+row);
 242|             matmul_q(m,MINI_INDEX_K,actq,acts,16,8,0,index_cache[start+row]);
 243|             matmul_q(m,MINI_Q_NOPE,actq,acts,16,8,0,queries[row]);
 244|             matmul_q(m,MINI_Q_PE,actq,acts,16,4,0,queries[row]+8);
 245|             rope(queries[row]+8,start+row);
 246|             matmul_q(m,MINI_INDEX_Q,actq,acts,16,8,0,index_queries[row]);
 247|         }
 248|         /* M1 · KV / index_cache 增量量化（父版 236/237 行）。位一致依据：旧行即第 0 至 start-1 行在后续 step 不再被写
 249|            （227/228 只写 start+row，229 只改该行的 +8..+11），所以全量峰值单调不减；新增行峰值 <= 旧峰值时
 250|            峰值与 s=clamp(peak/127) 都不变，int8 只由 s 与该元素自身决定，旧行 int8 保持即与全量重量化逐元素相同。 */
 251|         static float kv_peak, ikv_peak, kv_s, ikv_s; static unsigned kv_done;
 252|         if(start==0) { kv_peak=0; ikv_peak=0; kv_s=0; ikv_s=0; kv_done=0; }
 253|         float ks, iks, kvnp=0, ikvnp=0;
 254|         float *cf=&cache[0][0], *icf=&index_cache[0][0];
 255|         int8_t *kif=&ki[0][0], *ikif=&iki[0][0];
 256|         for(unsigned i=start*12;i<length*12;++i) { float a=cf[i]<0 ? -cf[i] : cf[i]; if(a>kvnp) kvnp=a; }
 257|         for(unsigned i=start*8;i<length*8;++i) { float a=icf[i]<0 ? -icf[i] : icf[i]; if(a>ikvnp) ikvnp=a; }
 258|         if(!kv_done || kvnp>kv_peak) {   /* 峰值改变（或 step 0 全是新增行）→ 全量重量化，与父版同式同序 */
 259|             ks=quantize(&cache[0][0],length*12,&ki[0][0]); kv_s=ks;
 260|             if(kvnp>kv_peak) kv_peak=kvnp;
 261|         } else {                          /* 标量不变 → 只量化新增行，逐元素与 quantize 第 38/39 行同式 */
 262|             for(unsigned i=start*12;i<length*12;++i) {
 263|                 int32_t q=rne_float(cf[i]/kv_s);
 264|                 kif[i]=(int8_t)(q < -128 ? -128 : q > 127 ? 127 : q);
 265|             }
 266|             ks=kv_s;
 267|         }
 268|         if(!kv_done || ikvnp>ikv_peak) {
 269|             iks=quantize(&index_cache[0][0],length*8,&iki[0][0]); ikv_s=iks;
 270|             if(ikvnp>ikv_peak) ikv_peak=ikvnp;
 271|         } else {
 272|             for(unsigned i=start*8;i<length*8;++i) {
 273|                 int32_t q=rne_float(icf[i]/ikv_s);
 274|                 ikif[i]=(int8_t)(q < -128 ? -128 : q > 127 ? 127 : q);
 275|             }
 276|             iks=ikv_s;
 277|         }
 278|         kv_done=length;
 279|         float qs=quantize(&queries[0][0],rows*12,&qi[0][0]);
 280|         float iqs=quantize(&index_queries[0][0],rows*8,&iqi[0][0]);
 281|         float score=clamp((qs*ks)/3.4641016151377544f), index=clamp(iqs*iks);
 282|         if(attention(user,step==0,rows,length,&qi[0][0],&ki[0][0],&iqi[0][0],&iki[0][0],score,index,ks,&attended[0][0])) return -2;
 283|         if(step) ++result->p2_calls; else ++result->p1_calls;
 284|         for(unsigned row=0;row<rows;++row) {
 285|             float value[8], projected[16], router[2]; int8_t activation[16]; uint16_t routed[16], shared[16];
 286|             for(unsigned j=0;j<8;++j) value[j]=bf(attended[row][j]);
 287|             matmul(m,MINI_ATTN_OUT,value,8,16,0,projected);
 288|             for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+projected[j]);
```
**M2（父版 239–261）**
```
 239|         float iqs=quantize(&index_queries[0][0],rows*8,&iqi[0][0]);
 240|         float score=clamp((qs*ks)/3.4641016151377544f), index=clamp(iqs*iks);
 241|         if(attention(user,step==0,rows,length,&qi[0][0],&ki[0][0],&iqi[0][0],&iki[0][0],score,index,ks,&attended[0][0])) return -2;
 242|         if(step) ++result->p2_calls; else ++result->p1_calls;
 243|         for(unsigned row=0;row<rows;++row) {
 244|             float value[8], projected[16], router[2]; int8_t activation[16]; uint16_t routed[16], shared[16];
 245|             for(unsigned j=0;j<8;++j) value[j]=bf(attended[row][j]);
 246|             matmul(m,MINI_ATTN_OUT,value,8,16,0,projected);
 247|             for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+projected[j]);
 248|             norm(m,MINI_MOE_NORM,hidden[row],normalized[row]);
 249|             matmul(m,MINI_ROUTER,normalized[row],16,2,0,router);
 250|             unsigned expert=router[1]>router[0] ? 1 : 0;
 251|             float s=quantize(normalized[row],16,activation);
 252|             if(expert_fn(user,expert,activation,s,m,routed) || expert_fn(user,2,activation,s,m,shared)) return -3;
 253|             result->p3_calls+=2;
 254|             for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+(bf(routed[j])+bf(shared[j])));
 255|         }
 256|         float final[16], logits[256];
 257|         norm(m,MINI_FINAL_NORM,hidden[rows-1],final);
 258|         matmul(m,MINI_LM_HEAD,final,16,256,1,logits);
 259|         unsigned best=0;
 260|         for(unsigned j=0;j<16;++j) result->final_hidden[step][j]=course_bf16_rne_bits(final[j]);
 261|         for(unsigned j=0;j<256;++j) {
```
**M2（候选 280–305）**
```
 280|         float iqs=quantize(&index_queries[0][0],rows*8,&iqi[0][0]);
 281|         float score=clamp((qs*ks)/3.4641016151377544f), index=clamp(iqs*iks);
 282|         if(attention(user,step==0,rows,length,&qi[0][0],&ki[0][0],&iqi[0][0],&iki[0][0],score,index,ks,&attended[0][0])) return -2;
 283|         if(step) ++result->p2_calls; else ++result->p1_calls;
 284|         for(unsigned row=0;row<rows;++row) {
 285|             float value[8], projected[16], router[2]; int8_t activation[16]; uint16_t routed[16], shared[16];
 286|             for(unsigned j=0;j<8;++j) value[j]=bf(attended[row][j]);
 287|             matmul(m,MINI_ATTN_OUT,value,8,16,0,projected);
 288|             for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+projected[j]);
 289|             norm(m,MINI_MOE_NORM,hidden[row],normalized[row]);
 290|             /* M2 · 复用 router 的量化输入（父版 249/251 行）。位一致依据：第 67 行 matmul 内部对同一 normalized[row]、
 291|                同一 n=16 做的 quantize 与第 251 行的 quantize 是同一输入同一函数；先量化一次，router 改用 matmul_q
 292|                复用同一 a 与同一 s——matmul_q 的 s*m->scale[id] 与原式 quantize 结果*m->scale[id] 同一乘序，累加与 rounded 同式。 */
 293|             float s=quantize(normalized[row],16,activation);
 294|             matmul_q(m,MINI_ROUTER,activation,s,16,2,0,router);
 295|             unsigned expert=router[1]>router[0] ? 1 : 0;
 296|             if(expert_fn(user,expert,activation,s,m,routed) || expert_fn(user,2,activation,s,m,shared)) return -3;
 297|             result->p3_calls+=2;
 298|             for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+(bf(routed[j])+bf(shared[j])));
 299|         }
 300|         float final[16], logits[256];
 301|         norm(m,MINI_FINAL_NORM,hidden[rows-1],final);
 302|         matmul(m,MINI_LM_HEAD,final,16,256,1,logits);
 303|         unsigned best=0;
 304|         for(unsigned j=0;j<16;++j) result->final_hidden[step][j]=course_bf16_rne_bits(final[j]);
 305|         for(unsigned j=0;j<256;++j) {
```
**M3（父版 252–270）**
```
 252|             if(expert_fn(user,expert,activation,s,m,routed) || expert_fn(user,2,activation,s,m,shared)) return -3;
 253|             result->p3_calls+=2;
 254|             for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+(bf(routed[j])+bf(shared[j])));
 255|         }
 256|         float final[16], logits[256];
 257|         norm(m,MINI_FINAL_NORM,hidden[rows-1],final);
 258|         matmul(m,MINI_LM_HEAD,final,16,256,1,logits);
 259|         unsigned best=0;
 260|         for(unsigned j=0;j<16;++j) result->final_hidden[step][j]=course_bf16_rne_bits(final[j]);
 261|         for(unsigned j=0;j<256;++j) {
 262|             result->logits[step][j]=course_bf16_rne_bits(logits[j]);
 263|             if(logits[j]>logits[best]) best=j;
 264|         }
 265|         result->tokens[result->count++]=best;
 266|         if(backend && backend->step_complete) backend->step_complete(user,step,best);
 267|         if(best==4) break;
 268|     }
 269|     return 0;
 270| }
```
**M3（候选 296–320）**
```
 296|             if(expert_fn(user,expert,activation,s,m,routed) || expert_fn(user,2,activation,s,m,shared)) return -3;
 297|             result->p3_calls+=2;
 298|             for(unsigned j=0;j<16;++j) hidden[row][j]=rounded(hidden[row][j]+(bf(routed[j])+bf(shared[j])));
 299|         }
 300|         float final[16], logits[256];
 301|         norm(m,MINI_FINAL_NORM,hidden[rows-1],final);
 302|         matmul(m,MINI_LM_HEAD,final,16,256,1,logits);
 303|         unsigned best=0;
 304|         for(unsigned j=0;j<16;++j) result->final_hidden[step][j]=course_bf16_rne_bits(final[j]);
 305|         for(unsigned j=0;j<256;++j) {
 306|             /* M3 · 去掉 logits 的第二次 bf16（父版 262 行）。位一致依据：logits[j] 由 matmul 第 82 行 rounded 写出，
 307|                rounded 等于 bf 套 course_bf16_rne_bits，已把值取整为 bf16 可表示数（低 16 位尾数为 0）；对已可表示的
 308|                尾数再做一次 RNE 是恒等，故直接取该 float 的高 16 位与 course_bf16_rne_bits 逐值相同，argmax 比较对象不变。 */
 309|             uint32_t ub; memcpy(&ub,&logits[j],sizeof ub);
 310|             result->logits[step][j]=(uint16_t)(ub>>16);
 311|             if(logits[j]>logits[best]) best=j;
 312|         }
 313|         result->tokens[result->count++]=best;
 314|         if(backend && backend->step_complete) backend->step_complete(user,step,best);
 315|         if(best==4) break;
 316|     }
 317|     return 0;
 318| }
 319| 
```

## 5 round3 · F2 行序自检（`grep -n` 原样，未跑脚本）

```text
22:done
121:  # digest 锚点断言：对每个成员（M0 / CTRL / CAND）都做；不等即非零退出，不继续比较周期
122:  exp=$(anchor_of "$key")
126:      echo "[run_s13][WARN] ANCHOR_MISSING q=$key（已给 --allow-missing-anchor：仅摸底，不得用于验收）" >&2
128:      echo "[run_s13][FATAL] ANCHOR_MISSING q=$key：该题没有封存锚点，digest 无法断言" >&2
131:    fi
140:    fi
142:  fi
145:  emit_row "$key" "$OUT/runs/$BID/$key/run.json"
146:done
```

改后行序 = 断言块（121–142）→ `emit_row`（145）→ `done`（146）：**断言通过才写 CSV 行**，断言失败/缺锚点的题不会在 `per-question.csv` 里留残留行。`exit 1`、三行 stderr 原文与 `ANCHOR_MISSING` 分支均未改（本轮只挪了 `emit_row` 的位置）。
