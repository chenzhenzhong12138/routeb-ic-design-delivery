# A/numeric-contract.md · A-F7 M0 数值合同

    对象：M0 = 叠加（V5 weight-stationary + 量化复用）
    主张：M0 与 C0/A0/Q0 在 q02 上**功能逐位一致**（token / hidden / logits / operator 序列）
    不主张：周期数不变、动态功耗或能耗为零变化
    数据来源：本轮 A/smoke.csv、A/runs/*-q02/console.log、本轮四份 ELF 的 objdump（未引 S4/T10 任何数字）

---

## 段 1 · 代码摘录（真行，带行号）

### 1.1 M0 的新函数 `matmul_q`（`src/combined_nano.c` 43–61）

    43: static void matmul_q(const mini_native_model *m, unsigned id, const int8_t *a, float as,
    44:                      unsigned in, unsigned out, unsigned transpose, float *y) {
    45:     float s=as*m->scale[id];
    46:     const int8_t *w=m->weight[id];
    47:     unsigned stride=transpose ? 1 : out;
    48:     for(unsigned j=0;j<out;++j) {
    49:         int32_t acc=0;
    50:         if(in) {
    51:             const int8_t *p=w+(transpose ? j*in : j);
    52:             unsigned k=0;
    53:             for(;;) {
    54:                 acc+=(int32_t)a[k]*(*p);
    55:                 ++k;
    56:                 if(k==in) break;
    57:                 p+=stride;
    58:             }
    59:         }
    60:         y[j]=rounded((float)acc*s);
    61:     }
    62: }

### 1.2 M0 的投影段：1 次 quantize + 6 次 matmul_q（`src/combined_nano.c` 226–234）

    226:             int8_t actq[16]; float acts=quantize(normalized[row],16,actq);
    227:             matmul_q(m,MINI_CKV,actq,acts,16,8,0,cache[start+row]);
    228:             matmul_q(m,MINI_KPE,actq,acts,16,4,0,cache[start+row]+8);
    229:             rope(cache[start+row]+8,start+row);
    230:             matmul_q(m,MINI_INDEX_K,actq,acts,16,8,0,index_cache[start+row]);
    231:             matmul_q(m,MINI_Q_NOPE,actq,acts,16,8,0,queries[row]);
    232:             matmul_q(m,MINI_Q_PE,actq,acts,16,4,0,queries[row]+8);
    233:             rope(queries[row]+8,start+row);
    234:             matmul_q(m,MINI_INDEX_Q,actq,acts,16,8,0,index_queries[row]);

- 6 路投影（CKV/KPE/INDEX_K/Q_NOPE/Q_PE/INDEX_Q）**只读**同一个 `actq`：`matmul_q` 的形参是 `const int8_t *a`（第 43 行），
  函数体内只有第 54 行读 `a[k]`，无任何对 `a` 的写入。
- `actq` 是**行内局部数组**（第 226 行），每次 `row` 迭代重新声明并只由 `quantize` 写一次，
  所以不存在「后一路把前一路的缓冲写坏」的别名问题。

### 1.3 对照 A0（V5）：同段是 6 次 `matmul`，每次在函数内部各自 quantize（`src/V5_nano.c` 205–212 与 43–46）

    205:             matmul(m,MINI_CKV,normalized[row],16,8,0,cache[start+row]);
    206:             matmul(m,MINI_KPE,normalized[row],16,4,0,cache[start+row]+8);
    207:             rope(cache[start+row]+8,start+row);
    208:             matmul(m,MINI_INDEX_K,normalized[row],16,8,0,index_cache[start+row]);
    209:             matmul(m,MINI_Q_NOPE,normalized[row],16,8,0,queries[row]);
    210:             matmul(m,MINI_Q_PE,normalized[row],16,4,0,queries[row]+8);
    211:             rope(queries[row]+8,start+row);
    212:             matmul(m,MINI_INDEX_Q,normalized[row],16,8,0,index_queries[row]);

    43: static void matmul(const mini_native_model *m, unsigned id, const float *x,
    44:                    unsigned in, unsigned out, unsigned transpose, float *y) {
    45:     int8_t a[16];
    46:     float s=quantize(x,in,a)*m->scale[id];

- A0 里同一行输入 `normalized[row]` 被 6 个 `matmul` 各自量化一次 ⇒ **每行动态 6 次 quantize**；
  M0 是**每行动态 1 次**（第 226 行）。二者量化的入参完全相同：`normalized[row]`，长度 `n=16`。
- 注意：6 次调用的 `in` 全部是 16（不只是 out=8 的那几路），所以「按 16 元素量化」这一件事在 A0 与 M0 两边完全一致。
- A0 的 `int8_t a[16]` 同样是函数内局部量，6 次调用各得一份内容相同的副本；M0 只是把这份副本提到了循环外复用一次。

### 1.4 对照 Q0：同段也是 1 次 quantize + 6 次 matmul_q，但专家段还是旧写法（`src/quant_nano.c` 210–218）

    210:             int8_t actq[16]; float acts=quantize(normalized[row],16,actq);
    211:             matmul_q(m,MINI_CKV,actq,acts,16,8,0,cache[start+row]);
    212:             matmul_q(m,MINI_KPE,actq,acts,16,4,0,cache[start+row]+8);
    214:             matmul_q(m,MINI_INDEX_K,actq,acts,16,8,0,index_cache[start+row]);
    215:             matmul_q(m,MINI_Q_NOPE,actq,acts,16,8,0,queries[row]);
    216:             matmul_q(m,MINI_Q_PE,actq,acts,16,4,0,queries[row]+8);
    218:             matmul_q(m,MINI_INDEX_Q,actq,acts,16,8,0,index_queries[row]);

⇒ Q0 与 M0 的投影段逐字同构；差别只在专家段（Q0 保留 combo 的专家实现，M0 用 V5 的 weight-stationary 专家）。
两版专家实现的输入是同一条 `activation`（`quantize(normalized[row],16,activation)`），这与 §11.1 A-F2 的源码双差是**两件事**：
双差讲「源怎么来的」，本文件讲「算出来的位模式为什么不变」。

### 1.5 objdump：matmul_q 只出现在 Q0/M0，调用点数与 disasm.md 一致

`build/M0/software/bios/bios.elf`，6 条投影调用（第 227/228/230/231/232/234 行一一对应）：

        4088:	jal	3cf4 <matmul_q.constprop.0>
        40a8:	jal	3cf4 <matmul_q.constprop.0>
        40dc:	jal	3cf4 <matmul_q.constprop.0>
        40f8:	jal	3cf4 <matmul_q.constprop.0>
        4118:	jal	3cf4 <matmul_q.constprop.0>
        4148:	jal	3cf4 <matmul_q.constprop.0>

`build/C0/software/bios/bios.elf`（同一段，走 `matmul`，其内部自带 quantize）：

    3f18:	jal	377c <matmul>
    3f3c:	jal	377c <matmul>
    3f74:	jal	377c <matmul>

静态 `jal` 计数（本轮四版，objdump -d --no-show-raw-insn 直数）：

| member | jal→matmul_q | jal→matmul | jal→quantize |
|---|---:|---:|---:|
| C0 | 0 | 9 | 6 |
| Q0 | 6 | 3 | 7 |
| A0 | 0 | 9 | 6 |
| M0 | 6 | 3 | 7 |

静态站点数不等于动态执行次数：A0 的唯一 `quantize` 站点在 `matmul` 体内（第 46 行），每次 `matmul` 调用都执行一次，
所以投影 6 路 ⇒ 每行 6 次；M0 的那 1 个站点在 `mini_native_generate` 内（第 226 行），每行只执行 1 次，`matmul_q` 体内无 quantize 站点。

---

## 段 2 · 论证 A：int8×int8→int32 的累加是精确整数运算，与顺序无关

**输入域与界**

- `a[k] ∈ [-128, 127]`（`quantize` 第 39 行显式饱和），`w` 元素同为 `int8_t`（模型权重）。
- 单次乘积 `|a[k]*w| ≤ 16384`（最大出现在 (-128)×(-128)；127×127=16129，( -128)×127=-16256）。
- 每个输出元素的累加项数 `in ≤ 16`（第 226–234 行与 `matmul` 内所有调用的 `in` 都是 16，其中 out=4 的两路只是 out 变小，in 仍为 16）。
- 故任意部分和 `|Σ| ≤ 16 × 16384 = 262,144`，相对 `INT32_MAX = 2,147,483,647` 有 **8,000 倍以上余量**；
  即使取最坏边界，也需要 `2^31 / 16384 = 131,072` 项才可能溢出，而本模型的 `in` 恒为 16。

**为什么这就够**

- 第 54 行 `acc+=(int32_t)a[k]*(*p);`：两个 `int8_t` 先按整型提升成 `int`，乘积在 32 位内精确（无溢出，不触发未定义行为），
  再加上 `int32_t` 的 `acc`，全程是**整数加法**——没有舍入、没有饱和、没有 float。
- C 标准保证有符号整数的加法在无溢出时**结合律与交换律精确成立**（等价于数学整数加法的模 2^32 表示，而本加法域远小于 2^31，不会绕回）。
  因此：任意循环顺序、任意分块（out 方向分块、in 方向分段）、任意指针递推（`p+=stride` 的走法），
  只要加数集合与正负相同，最终 `acc` 的**位模式必然相同**。
- 唯一的浮点在最后一步：第 60 行 `y[j]=rounded((float)acc*s);` —— 它在**整数求和完成之后**才发生一次，
  且 `acc` 与 `s` 对同一表达式取值相同，所以舍入结果也相同。整数阶段换顺序不影响浮点阶段。

**这条保证的边界（必须写清）**

> 它保证的是「**同一个数学表达式换计算顺序不变**」，不是「换算法不变」。
> 换成 float 累加、换成 int16 累加、或改变量化 scale 的选取，都不在本论证的覆盖范围内。

**M0 是否落在被覆盖的范围里**：是。M0 与 A0 的累加表达式逐项同构（段 1.1 第 54 行 vs 段 1.3 的 `matmul` 同一行），
改变的只是「由谁持有那份 int8 缓冲」以及「缓冲在循环里的位置」，没有改加数集合、没有改数值类型、没有改 scale 的计算方式。

---

## 段 3 · 论证 B：quantize 是纯函数，所以「1 次 == 6 次」

`src/combined_nano.c` 33–42：

    33: static float quantize(const float *x, unsigned n, int8_t *out) {
    34:     float peak=0;
    35:     for(unsigned i=0;i<n;++i) { float a=x[i]<0 ? -x[i] : x[i]; if(a>peak) peak=a; }
    36:     float s=peak ? clamp(peak/127.0f) : 1.0f;
    37:     for(unsigned i=0;i<n;++i) {
    38:         int32_t q=rne_float(x[i]/s);
    39:         out[i]=(int8_t)(q < -128 ? -128 : q > 127 ? 127 : q);
    40:     }
    41:     return s;
    42: }

**纯函数性（逐条对代码）**

1. **无静态/全局状态**：局部变量 `peak/s`，输出只经形参 `out`；函数体内无 `static`、无全局写、无 `m->` 之类的模型状态读写。
2. **无随机源**：没有 rand/time/getenv/读 IO；输入只有 `(x, n)`。
3. **无时间/环境依赖**：`clamp` 与 `rne_float` 都是定点的位操作/算术，不查表以外的外部状态（LUT 是编译期常量，写入 ROM 后只读）。
4. **定点 rne + 饱和**：第 38 行 round-to-nearest-even，第 39 行对 int8 两端显式饱和。同输入 ⇒ 同 `q` ⇒ 同 `out[i]` 位模式。
   **不给容忍度、不做浮点容差比较**——本论证比的是 int8 缓冲的**逐字节相等**，不是「接近」。
5. 返回的 `s` 也只依赖 `peak`，同样确定；`matmul_q` 用它算 `as*m->scale[id]`（第 45 行），与 `matmul` 内部的 `quantize(...)*m->scale[id]`（段 1.3 第 46 行）**是同一个表达式**。

**由此得到「1 次 == 6 次」**

- 6 次调用的入参完全相同：`normalized[row]`（同一数组、同一 `n=16`）。
  ⇒ 6 次各自算出的 `(s, a[0..15])` 逐位相同（纯函数，同输入同输出）。
- 所以「先在 226 行算一次、复用 6 次」与「6 路各自算一次」得到的是**同一份 int8 缓冲与同一个 scale**，不是「等价物」而是同一值。
- 唯一的真实风险是**别名/覆盖**（后一路把缓冲写坏）。本代码不成立：`actq` 是行内局部量且只被 quantize 写一次；
  `matmul_q` 的形参是 `const int8_t *`，函数体内只读不写（段 1.1 第 54 行）。故 6 次调用之间不存在写-写或写-读冲突。

---

## 段 4 · 运行级证据（本轮实测，未引 S4/T10）+ 边界

**4.1 四版 q02 的 console.norm digest 全部等于归档值**

| member | q02 digest | == 324c7cb8…df7b0 |
|---|---|---|
| C0 | 324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0 | YES |
| Q0 | 324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0 | YES |
| A0 | 324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0 | YES |
| M0 | 324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0 | YES |

**4.2 这个 digest 覆盖的是全量输出，不只是 token**

- 归一化保留 `STUDENT_NATIVE_TOKEN step token hidden logits` 的**全部位模式**（hidden 16 个/步、logits 256 个/步，逐元素比较），
  同时保留 `STUDENT_NATIVE_OPERATOR op=N` 序列与 `CPU status count`；只丢弃 cycles/instructions/ibus/dbus 等计时量（norm_console.py bit-exact-v1）。
- 非空校验（run1.py，smoke.csv 命题）：四版均 `n_token=4 / n_hidden=4×16=64 / n_logits=4×256=1024 / anomaly=[]`。
  ⇒ hidden 与 logits 是**真算出来的全量比对**，不是空输出撞 digest。
- token 序列：四版均 `23 52 109 4`；完成标记四版均 `STUDENT_NATIVE_CPU_COMPLETE count=4 p1=1 p2=3 p3=14`
  ⇒ operator 级控制流也逐位一致（p1/p2/p3 计数相同）。

**4.3 M0 与 A0 / Q0 的 digest 关系（叠加的可加性在数值层）**

- M0 的 digest == A0 的 digest：说明「加上量化复用」没有破坏 V5 的输出（V5 的 weight-stationary 专家是数值路径改变最大的一块，
  仍然逐位一致）。
- M0 的 digest == Q0 的 digest：说明「再叠加 V5」没有破坏量化复用版的输出。
- 于是 M0 与 A0、Q0、C0 两两相等 ⇒ 两条改动各自保序、叠加之后仍保序。
  这是**数值**层的可加性（输出位模式），与 B 包要做的**周期数**可加性（delta 分解）是两件不同的事，不能互相替代。

**4.4 边界句（照抄，不许省略）**

> **本轮只声明功能逐位不变（token/hidden/logits），不据此声明动态功耗或能耗变化为零；
> 也不声明周期数不变（裸建周期各不相同，见 smoke.csv）。**

---

## 段 5 · 结论与不可外推的部分

1. M0 相对于 A0/Q0 的改动，在**整数域**是「换持有者 + 换顺序」，加数集合不变，故 int32 累加逐位相同（段 2）。
2. 在**量化域**是「同一纯函数从 6 次调用变成 1 次 + 6 次只读复用」，输入相同故输出 int8 缓冲逐位相同（段 3）。
3. 两点合起来预测「功能逐位一致」，与 §4.1–4.3 的实测（4/4 digest 相等、全量 hidden/logits、operator 级一致）相符。
4. 不可外推：本论证**不**覆盖周期数、访存字节数、功耗/能耗；也不覆盖 q02 之外尚未实跑的题（q06 只做了 ROM 绑定与字节级校验）。
5. 也不覆盖「换成 float 或 int16 累加仍等价」这类更强主张——本论证只对当前 int8×int8→int32 路径成立。
