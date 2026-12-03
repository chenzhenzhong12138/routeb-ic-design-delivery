# candidate/notes.md · S7F-A

## 改了什么

只新增执行入口脚本，**一行算法源码都没改**：

- `tools/build4.py`（由 `s4a_build.py` 改写）：去 rmtree 改改名、DL/IMG 断言、.o/.d 记账、编进源 SHA 断言、nm 类型列修正。
- `tools/rom12.py`（新写）：真参数的逐题 ROM 生成 + 落盘自校验。
- `tools/run1.py`（新写）：单实例串行运行，自己 PID 管理，三指标 + 非空判据 + 原样归一化。
- `tools/evidence.py`（新写）：把构建根的真实产物汇总成 A/ 下的表。

四份源保持 registry 身份不变：C0 b3ccf5cb…、Q0 2b586357…、A0 1f8ade4e…、M0 c20ddd35…（与 profile 第 3 节逐字节相等）。

## 为什么

上一轮 S7 卡在两处：执行入口本身不满足本轮硬约束（rmtree / 硬编码路径 / nm 列错 / ROM 入口不接受参数），
以及 wsl.exe 的 E_ACCESSDENIED。本轮按约束重写入口并实测环境——E_ACCESSDENIED 未复现，四版都建起来了。

## 预期收益

**不声明任何收益。** 本包只回答「能不能建、能不能逐位一致地跑出一次 q02」，B 包才做受控对照与归因。
smoke.csv 里的 bare cycles 只作绝对水位，禁止当收益（profile 第 5 节）。

## 已知风险

1. 裸建 T 不同 ⇒ 与 S4 的 3,980,419 / 3,800,443 不可比，已记 baseline_drift=CROSS_RUN_DIFF，未做任何调和。
2. `matmul_q` 实为 `matmul_q.constprop.0`（GCC clone），后续按全名筛符号会误判缺失。
3. q06 只生成 ROM、未实跑；B 包第一次跑 q06 若 digest 不符，先查 ROM 是否该题（imm/CRC 已自校验）。
4. `quantize` 调用点在 `mini_native_generate`/`matmul` 上而不在 session 体内，B 包做 6→1 归因时口径按函数分布写。
