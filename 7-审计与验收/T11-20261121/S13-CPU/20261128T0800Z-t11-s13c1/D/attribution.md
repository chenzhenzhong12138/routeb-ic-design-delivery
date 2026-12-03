# D/attribution.md · 插桩归因臂（q02）

> **本臂不进比较、不登记收益。** 它用独立构建目录（`E/D/probe/build/M0\`）与独立二进制（`bios.elf` `fe1eb114…67ea` / `bios.bin` `3c059277…925d`）在同一候选源上加探针，只为回答「周期花在哪、下一处改哪里」。

## 1 探针怎么做的

- 计时入口：`csrr mcycle`（与本工程 `student_mini_native_session.c` 取 session 周期的同一入口），只取低 32 位。
  **先试过 `accelerator.h` 的 `ACCEL_CYCLES_LO`，实测恒读 0**（`D/probe/runs/PROBE/q02.superseded-*` 是那次的结果，段周期全 0），已弃用并记录在此。
- 插桩点：`quantize`（按调用点 0–8 分类）、`norm`/`matmul`/`matmul_q`（按张量 id 分别成段）、`rope`、embed 循环、`attention` 调用、`expert` 调用（每次计 2 个 expert 调用）、logits 写+argmax。
- 每步打印一行 `PROBE step=… seg=… cycles=… calls=…`，共 102 行（4 步）。原始日志 `D/probe/q02-probe.log`（= 该次 `console.raw`），分段表 `D/probe/q02-segments.csv`。

## 2 分段实测（q02，PROBE 版 session = 3,612,369 cycles）

| seg | 段 | cycles | calls |
|---|---|---:|---:|
| 41 | `matmul` MINI_LM_HEAD（16×256，4 步） | 584,149 | 4 |
| 12 | expert 调用（2 次/行） | 497,637 | 14 |
| 11 | attention 调用 | 161,708 | 4 |
| 10 | rope | 109,803 | 14 |
| 13 | logits 写 + argmax | 100,999 | 4 |
| 63 | `norm` MINI_MOE_NORM | 101,264 | 7 |
| 64 | `norm` MINI_FINAL_NORM | 100,236 | 4 |
| 51 | `matmul` MINI_ATTN_OUT | 99,126 | 7 |
| 08 | `quantize`@actq（attn 输入） | 90,119 | 7 |
| 04 | `quantize`@activation（expert 输入） | 88,599 | 7 |
| 05 | `quantize`@matmul 内部（与 matmul 段**重叠**，只作分解） | 101,438 | 11 |
| 02 | `quantize`@queries | 65,164 | 4 |
| 62 | `norm` MINI_ATTN_NORM | 58,825 | 7 |
| 03 | `quantize`@index_queries | 43,832 | 4 |
| 09 | embed 循环 | 38,531 | 7 |
| 00 | `quantize`@KV 全量（父版 236，M1 保留的全量路径） | 37,425 | 1 |
| 06 | M1 增量量化 KV 新行 | 29,321 | 3 |
| 01 | `quantize`@index 全量（父版 237） | 24,657 | 1 |
| 07 | M1 增量量化 index 新行 | 15,345 | 3 |
| 25–30 | `matmul_q` × 6（Q_NOPE/Q_PE/INDEX_Q/CKV/KPE/INDEX_K） | 29,248/15,111/29,975/30,109/15,061/30,163 | 各 7 |
| 32 | `matmul_q` MINI_ROUTER（M2 之后走这里） | 8,646 | 7 |

互斥段合计 **2,405,053** cycles。

## 3 覆盖度判据（<2%）——**未达标，如实记录**

- 互斥段合计 2,405,053 与同题 session 3,612,369 的差为 **1,207,316**（远大于 2%）。
- 已知的洞，按量级排序：
  1. **探针自身的打印**：102 行 `PROBE` + 每步扫 100 个槽位，全部落在被测段之外（UART 模拟输出在本题很贵）；
  2. BIOS 启动/ROM 校验/退出与 `print64` 打印 272 个数/步也不在段内；
  3. 步内零碎开销（循环自增、`memset`、`step_complete`）。
- 要把它压到 2% 以内，需要「先累计、末尾一次性打印」的版本再跑一次；本轮预算内未做，故**按任务书要求如实写「探针有洞」**。
- 因此下表的周期量级只用于**排序与量级**，不得当作可登记的收益。

## 4 候选表（可删的操作 / 省周期估计 / 覆盖题目 / 最先能测的原型）

| 可删的操作 | 省周期估计（来源） | 覆盖题目 | 最先能测的原型 |
|---|---|---|---|
| **M1** 每步对旧 KV/index 行全量重量化（父版 236/237） | 已实现：q02 省 571,056、q06 省 3,966,619（实测 Δ）。段证据：全量路径只剩 1 次（37,425+24,657），增量路径 3 次（29,321+15,345） | q02、q06（12 题通用） | 已冻结为本轮候选，见 `C/summary.md` |
| **M2** router 重复量化（父版 249+251） | 已实现：router 现在走 `matmul_q`（seg=32，8,646/7 calls），删掉一次 16 元素 quantize/call | q02、q06 | 已冻结 |
| **M3** logits 二次 bf16（父版 262） | 已实现：logits 段现为 100,999/4 calls（含 argmax，无法再细分） | q02、q06 | 已冻结 |
| **M4** norm 权重每次重算 `(float)w*scale`（父版 91） | 已实现：norm 三段合计 260,325/18 calls | q02、q06 | 已冻结 |
| **P-新1** `matmul` LM_HEAD 的 16×256 全量投影（每步都算满 256 个 logits） | 584,149/4 calls ≈ 146,037/次，是本包**最大单段**。可删的操作：只对 top-k 候选列做投影需改数值合同 ⇒ 本轮不做；可删的是「每列重复的 `rounded`+`(float)acc*s` 标量乘」 | q02、q06 | 先做「`matmul_q` 内 `s` 提到循环外 + 去掉重复 `rounded`」的等价改写，再用本探针量该段 |
| **P-新2** expert 段 2 次调用/行（routed + shared） | 497,637/14 calls ≈ 35,545/次；`mini_native_scalar_expert` 内部 gate/up 用 2 项展开、down 用 2 项展开，尚无「重复做同一件事」的等价改写点 | q02、q06 | 先用探针把 expert 内部按 gate/up/silu/down 四段细分（当前只测了整函数） |
| **P-新3** attention 标量核 | 161,708/4 calls ≈ 40,427/次；内部对每个 visible token 重算 `iq·ik` 与 `q·k`，visible 随步增长 | q02、q06 | 把 softmax 的 `numerator`/`denominator` 递推保留（父版已递推），改为「只对新增 token 做 `q·k`」——需先证明 q 在不同 step 间不变 |
| **P-新4** rope 每步重算 | 109,803/14 calls ≈ 7,843/次；`a` 只依赖 position，`sin/cos` 每次 5+6 次多项式 | q02、q06 | 按 position 建 `sin/cos` 小表（position ≤ 32），先测 32×2 项表的内存代价 |
| **P-新5** logits 写 + argmax | 100,999/4 calls；argmax 与 bf16 写在同一循环 | q02、q06 | 合并为一次遍历（已是），可试「只写前 16 位 + argmax 同循环」——M3 已做掉一半 |

## 5 边界

- 本臂二进制与 M0/CAND 都不同（`bios.bin` 47,956 B），**任何与 M0/CAND 的周期差都不能当收益**。
- 探针版 session（3,612,369）比 CAND（2,689,727）大，正是探针开销；只用于段间相对比较。
- 覆盖度未达 2%（见 §3），分段值只作排序依据。
