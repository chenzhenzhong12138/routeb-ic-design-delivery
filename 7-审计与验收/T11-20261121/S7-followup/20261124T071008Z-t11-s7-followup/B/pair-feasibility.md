# B1 · 配对可行性与三态（零构建，从 A 的四份符号表机械重算）

    输入：A/symbols-{C0,Q0,A0,M0}.csv（nm -n -S --defined-only，type 取第 3 列）
    重算者：B implementer（不采信 planner 初判，逐符号重算）
    产出：B/symdiff-{C0-Q0,C0-A0,A0-M0,A0-Q0}.csv、B/pin.csv、本文件

## 0. 结论（四对三态）

| pair | ctrl | cand | state | 可测 | 依据 |
|---|---|---|---|---|---|
| P1 | C0 | Q0 | REORDER_INFEASIBLE | 否（NOT_MEASURED） | 公共符号相对次序改变：C0 是 expert → matmul，Q0 是 matmul → expert |
| P2 | C0 | A0 | PIN_FUNC_ALIGNED | 是 | 次序完全一致；唯一变长函数 mini_native_scalar_expert 起点相等（0x30d8）、Δsize=+136 B，其后 95 个公共符号一律 +136 |
| P3 | A0 | M0 | REORDER_INFEASIBLE | 否（NOT_MEASURED） | 同 P1 的次序互换（叠加量化复用不改变落位次序） |
| P4 | A0 | Q0 | REORDER_INFEASIBLE | 否（NOT_MEASURED） | 次序互换 + expert Δsize=−136 B + 新增 rounded/matmul_q.constprop.0 |

**对 planner 待复核假设的裁决：确认**（P2 唯一可测；P1/P3/P4 因 matmul 与 mini_native_scalar_expert 落位次序互换而不可测）。
但 planner 描述的细节有一处需要修正：A0 相对 C0 **并非只有 expert 变长**——朴素按名字比对还会报出 print_size/print_progress 的 size 差，
那是**同名 static 函数在两个翻译单元各有一份**造成的配对假象（见 §3），去重后只剩 expert 一项。

## 1. 热函数落位次序（nm 地址升序，实测）

    C0 : session 0x2728(0x5a8) -> expert 0x2cd0(0xb8)  -> quantize 0x2ef8(0x1e0) -> mini_native_scalar_expert 0x30d8(0x224) -> matmul 0x377c(0x11c)
    A0 : session 0x2728(0x5a8) -> expert 0x2cd0(0xb8)  -> quantize 0x2ef8(0x1e0) -> mini_native_scalar_expert 0x30d8(0x2ac) -> matmul 0x3804(0x11c)
    Q0 : session 0x2728(0x5a8) -> expert 0x2cd0(0xb8)  -> quantize 0x2ef8(0x1e0) -> matmul 0x34b0(0x118) -> mini_native_scalar_expert 0x35c8(0x224) -> matmul_q.constprop.0 0x3c6c(0xd0)
    M0 : session 0x2728(0x5a8) -> expert 0x2cd0(0xb8)  -> quantize 0x2ef8(0x1e0) -> matmul 0x34b0(0x118) -> mini_native_scalar_expert 0x35c8(0x2ac) -> matmul_q.constprop.0 0x3cf4(0xd0)

C0/A0 = 「expert 在前、matmul 在后」；Q0/M0 = 「matmul 在前、expert 在后」。
nop 填充只能把符号**单调后移**，无法把已经提前的 matmul 挪回去 ⇒ 任何 T 都补不平。

## 2. 为什么 P1/P3/P4 是无解而不是「还没试够」

- 次序不同这一条与 T 无关：T 只在函数体内插 nop，不改函数在 .text 的链接次序（次序由 gcc 的编译单元内函数排布决定，四个源文件的函数定义次序不同）。
- 位移向量非单调：P1 的公共符号 addr 差分布 {0:38, +204:89, +220:1, +1264:3, −716:1, −1348:1, −2308:1}；
  P4 为 {0:38, +68:89, +84:1, +1128:2, +1264:1, −852:1, −1484:1, −2444:1}。
  出现**负位移**即证「后面的符号反而更靠前」，nop 单调后移不可能修复。
- 除次序外还有代码体差异（P1/P3/P4）：matmul 284→280 B、norm 352→348 B、rope 616→608 B、mini_native_generate 2164→2148 B，
  并新增 rounded 与 matmul_q.constprop.0。这些是量化复用改写的真实代码后果，不是填充能抹平的。

## 3. 配对口径修正（必须披露的坑）

四份符号表里 print_size / print_progress **各有两份**（不同翻译单元里的同名 static 函数，一份 type t、一份 T）。
若按名字做字典配对（第一版实现就是这么写的），会把两份错配成一份，产出 +212/+36 的假 size 差与 +3672/+3884 的假地址差。
本文件与 B/pin.csv 的最终口径是 **(name, 第 k 次出现按地址升序)** 配对：去重后 C0 vs A0 的 size 差只剩 mini_native_scalar_expert(+136)，
addr 差分布收敛为 {0:39, +136:95}——单调、无负位移，与 S4 已验证的配方一致。
symdiff-*.csv 保留了 occurrence 列，可逐行复核。

## 4. P2 需要的 pad 清单（B2 照此构建）

| 项 | C0 侧 | A0 侧 |
|---|---|---|
| norm 体内 nop（两侧同加，保证 rom 同长） | 24 words = 96 B | 24 words = 96 B |
| mini_native_scalar_expert 体内 nop（补平 A0 天然大出的 136 B） | 34 words = 136 B | 0 |
| 合计填充 | 232 B | 96 B |
| 期望 rom_bytes | 45,996+232 = **46,228** | 46,132+96 = **46,228** |

pad 必须留在函数体内（.rept/NOP word 0x00000013），且 [expert 起, expert+pad) 区经 objdump 证为全 nop——
这两条在 B2 用实建产物验，不在本文件里预设。
