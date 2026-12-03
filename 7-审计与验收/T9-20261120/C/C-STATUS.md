# T9 · 任务包 C —— 未开始（依赖未满足）

- 日期：2026-11-20
- **状态：NOT_STARTED**（不是失败，是被调度条件挡住）
- 原因：调度规定「C 在 A 通过后开始」。本轮 A 到预算末仍未给出「逐位一致 + TTFT 稳定收益」的通过结论（见 `A/A-REPORT.md`），因此 C 没有开跑，避免在父版未定时先动 GPU 算子。

## 已确认的入口（下一轮可直接用）

| 项 | 路径 |
|---|---|
| 生产基线源码 | `8-本轮实验/GPU完整候选板-20261109/source-and-apps/production-baseline/student_mini.cu` |
| 同硬件 1000 条历史日志 | `8-本轮实验/GPU同硬件全1000-20261108/*.log`（每条一个 case） |
| P1-only 独立父链 | `8-本轮实验/GPU-P1-only-dispatch-probe-20261118/status.json` |
| 重编工具链 | 与 T9 B 相同的 `cucc` 流程（`7-审计与验收/T9-20261120/B/native_nano_instr_00.cu` 的编译命令可复用，去掉 `-l:libOpenCL.so.1` 之外的差异即可） |

## 下一轮的三例与判据（已冻结，未执行）

1. `P2-MINI-02` seed 1（正常 P2）
2. `P2-MINI-30` seed 1（DMA 故障路径）
3. `P1-MINI-01` seed 1（对照）

判据：输出位一致、故障状态与事件一致、指令数下降、目标周期下降、外存 beat 不增加。若指令/周期几乎不变 → 先查编译器是否已经把 P2 分支的索引打分消掉（看生成的反汇编里是否还有该点积循环），再决定是否继续。

## 恢复入口

```bash
# 1) 复制生产基线到独立目录，只把 index-score 计算移进 P1 分支
cp <生产基线>/student_mini.cu ~/t9/work/C/student_mini_p2noskip.cu
# 2) 用 T9 B 的 cucc 命令重编（改输入文件名与 -o）
# 3) 用同一 case 向量跑三例，记录 output bits / status / instrs / cycles / beats
```
