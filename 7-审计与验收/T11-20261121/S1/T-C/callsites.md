# S1-T-C · 9 个 matmul 调用点（file:line 与实测）

    文件: student-mini-v1-cpu-gpu/sources/software/student_mini_native_nano.c（214 行）
    函数: static void matmul(const mini_native_model *m, unsigned id, …)  nano.c:36–46

## 1 调用点

| id | 调用点 | 行 | model id | in→out | transpose | 每 step/row |
|---|---|---|---|---|---|---|
| mm1 | generate 行循环 | nano.c:171 | MINI_CKV | 16→8 | 0 | 每 row |
| mm2 | generate 行循环 | nano.c:172 | MINI_KPE | 16→4 | 0 | 每 row |
| mm3 | generate 行循环 | nano.c:174 | MINI_INDEX_K | 16→8 | 0 | 每 row |
| mm4 | generate 行循环 | nano.c:175 | MINI_Q_NOPE | 16→8 | 0 | 每 row |
| mm5 | generate 行循环 | nano.c:176 | MINI_Q_PE | 16→4 | 0 | 每 row |
| mm6 | generate 行循环 | nano.c:178 | MINI_INDEX_Q | 16→8 | 0 | 每 row |
| mm7 | generate 行循环（注意力之后） | nano.c:190 | MINI_ATTN_OUT | 8→16 | 0 | 每 row |
| mm8 | generate 行循环（MoE 路由） | nano.c:193 | MINI_ROUTER | 16→2 | 0 | 每 row |
| mm9 | generate step 尾部 | nano.c:202 | MINI_LM_HEAD | 16→256 | 1 | 每 step |

与 `S1/T-A/counter-sites.csv` 的交叉：T-A 记录的是 3 个**计数区间**（op1/op2/op3）的包裹点，不列 matmul 调用点；
本表由源码逐行核对得到（9 行 `matmul(` 调用，与 T-A §2.2 调用图列出的 9 处一致：171/172/174/175/176/178/190/193/202）。

## 2 探针边界

matmul 探针不包住函数入口的 `float s=quantize(x,in,a)*m->scale[id];`（nano.c:39），
而是从 **39 行之后** 开始、45 行之后结束——即“MAC 双循环 + rounded + 输出写回”。
原因：入口的 `quantize(x,in)` 由独立的 `quantize` 块（id 14，探针在 quantize() 体内）计量，
若 matmul 探针包住它就会形成嵌套。故本表 cycles **不含**该次输入量化；
该量化已计入 `quantize` 块（passB: 2,228,145 cycles / 142 calls）
（r1 旧值 2,354,162 已作废，原因是 r2 重新落位重建 ROM——新增 generate_prologue / dump_printf 探针——S_instr 由 6,942,620 落到 6,505,088，quantize 随之变化；**计算未变、调用次数未变（142 次）**，非计算改变）。

## 3 实测（Pass A，S_instr = 7,707,436）

见 results.json `passA.matmul_callsites`。合计 1,270,284 cycles；其中 mm9（LM_HEAD 16→256）单点 790,631 cycles /
5 calls / 单次 158,126.20 cycles，是 9 个调用点里最大的一个（每 token 一次）。
