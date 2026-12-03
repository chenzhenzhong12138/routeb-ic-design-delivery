# S6-B · 候选说明（未冻结）

## 状态

stopped / SC5_PIN_INFEASIBLE。**没有候选被冻结**：candidate/manifest.json 的 frozen_candidate 为 null。

## 本包做了什么

1. 在 D:/RouteB-work/T11-20261121-S6/b 自建三份构建：父版裸建 C0（45,996 B / 026855f4，与 S4 记录逐字节一致）、
   V6 裸建 B0（46,524 B / 56bf2972）、父版+填充 Cp（92 words 头 + 40 words 尾 = 528 B → 46,524 B）。
2. 用三份 nm -n -S 逐条机械核对 P1：P1.1 过、P1.3c 过；P1.2 / P1.3a / P1.3b / P1.4a / P1.4b 全部不过；P1.5 因 SC5 未跑。
3. 把失败原因做成可复算的证明（pad-scheme.md §4）：真实 head_pad 需求 1520 B > 528 B 预算，
   且父版与 V6 的函数落位顺序不同，nop 只能往后推，任何落点/任何 T 都无解。

## 为什么没有候选

任务的产物是配对 Δ，而 Δ 需要 Cp 与 B0 在同一热代码起点上跑。Cp 从 matmul 起的 129 个符号已经和 B0 完全对齐（0/0），
但 expert 与 attention(.part.0) 这 3 个符号在窗口 [0x30d8, 0x398c) 里顺序不同，钉不住。
在这种状态下跑配对，测到的是落位抽签，不是受控增量——正是任务书 §1 明令不接受的东西。

## 已知风险 / 留给下一棒

- Cp 的 528 B 总量、尾段对齐、tail 会被执行这三件事都验证过了；问题只在头段（prologue 挡住 + 顺序不同）。
- 若 planner 愿意把 P1.2 降为 matmul 及其后 0/0，Cp 现有符号表已满足，可直接复用 build/Cp，不必重建（省 245 s）。
- build/Cp、build/C0、build/B0 都留在 work_root，SHA 已记进 candidate/manifest.json，可复算。
