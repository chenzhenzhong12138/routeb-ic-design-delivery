# T8 · 任务包 A 报告 —— 把 T7 的跑法变成可重复入口（q0、q3）

- 日期：2026-11-20 21:20–21:22 (+08:00)
- 角色：实现员
- **结论：PASS** —— q0、q3 均 `exit=0`，token 与冻结期望逐项相同（4 步 / 7 步），两份日志都有目标周期
- 入口：`A/run_question.py`（收题号 + 输出目录），环境沿用 T7 三件套

---

## 1. 入口用法

```bash
# 在 WSL 内
python3 ~/t8/run_question.py --qidx 03 --out ~/t8/out/A-q3 --timeout 1800
```

- `--qidx`：题号 00–11，对应 `8-本轮实验/Nano冻结问题GPU目标-20261108/<NN>/`（该目录自带本题的 `native_nano` 与 `image.bin`）
- `--out`：输出目录，脚本写 `meta.txt`、`run.log`（原始 stdout+stderr 字节流）、`timings.json`（逐行到达时刻）、`result.json`
- `--timeout`：外层超时（默认 1800 s），到点发 SIGTERM 并记 `timed_out`
- 期望值不是硬编码：脚本读 `8-本轮实验/Nano冻结问题双端验收-20261108/completion.json` 取本题的 `tokens/steps/image_sha256` 写进 meta 与 result，便于逐题对账
- 环境：复用 T7 的 `~/t7-q0/deps/ocl-icd`（loader）、`~/t7-q0/icd`（pocl.icd）、`~/t7-q0/shim/llvm`（clang/ld.lld 别名）+ 交付里的 librtlsim/libvortex-rtlsim

## 2. 两次运行

| 项 | q0（你好呀） | q3（你叫什么） |
|---|---|---|
| 题号目录 | `00` | `03` |
| 二进制 SHA | `d1fa240e…f4090b`（与 T7 同物） | `8cf2e77e…8714e1` |
| 镜像 SHA | `8f27d85e…8606c0`（与 T7 同物） | `4db43392…72dd78` |
| 退出码 | **0** | **0** |
| 墙钟 | 51.0 s | 75.1 s |
| 步数 | **4**（期望 4） | **7**（期望 7） |
| token | **23,52,109,4**（= 期望） | **67,73,58,30,68,8,4**（= 期望） |
| 目标计数 | `PERF: instrs=672329, cycles=6689926, IPC=0.100` | `PERF: instrs=1059540, cycles=10558041, IPC=0.100` |
| chipStar 缓存 | **命中**（`Loaded from cache`，编译 3.59 s，来自 T7 的同一 kernel） | **未命中**（`building directly`，全新构建） |
| 预算/超时 | 1800 s，未触发 | 1800 s，未触发 |

q0 的 cycles 与 T7 的 6,689,926 **逐位相同** —— 同一后端、同一二进制、确定性可重复。

## 3. 判据核对

| 判据（PLAN.md 冻结） | 结果 |
|---|---|
| 两题都跑完 | ✅ 均 exit=0 |
| q0 4 步输出逐项匹配 | ✅ 23,52,109,4 |
| q3 7 步输出逐项匹配 | ✅ 67,73,58,30,68,8,4 |
| 原始日志都有目标周期 | ✅ 两份都有 `PERF: instrs=…, cycles=…` |
| 记录缓存是否命中 | ✅ q0 命中、q3 未命中（见上表） |
| 记录实际后端 | ✅ `VORTEX_DRIVER=rtlsim`；同二进制同输入给出与 T7（LD_DEBUG 已证装载 librtlsim/libvortex-rtlsim）逐位相同的 cycles |

## 4. 一个顺带发现（交给 D 包，已按独立验收 N1 修正）

最初我用 `timings.json` 得出「所有 token 在退出瞬间到达」——**独立验收员证明这是采集伪影**：`p.stdout.read(4096)` 在管道上阻塞到满 4 KiB 或 EOF，行时间戳是「读到的时刻」而不是「写出的时刻」（q0 42 行里 38 行挤在 0.1 ms 内，而首末行自带的 chipStar 时间戳真实跨度 50.7 s）。

**但结论仍然成立，依据要换成源码**：`native_nano.cu:610-624` 显示整个生成是**一次 kernel launch**（`native_nano_kernel` 内部调用 `mini_native_generate` 跑完全部步），host 在 `cudaDeviceSynchronize()` 之后才一次性回读并循环 printf 所有 token。

→ 所以从现有二进制**拿不到「首 token 时刻」和「逐 token 间隔」**，host 侧只有整段时长；D 包据此收敛（不再引用 timings 的 t 值）。

## 4.1 独立验收发现的三处需修正表述

| 编号 | 原表述 | 更正 |
|---|---|---|
| N1 | 「timings 显示 token 同时到达」 | 采集伪影；TTFT 不可得的依据是源码（单 kernel + 同步后打印） |
| N3 | 「q0 cycles 与 T7 result.json 相同」 | T7 的 result.json 无 cycles 字段；6,689,926 出自 T7 的 `run.log` PERF 行 |
| N4 | 「q0 命中缓存（编译 3.59 s）」 | 命中缓存层但仍有 `clProgramBuild took 3.59067 s`，比 q3 冷编译 2.97 s 还长；缓存标记不能当耗时论据 |

另记：两份日志都有 `[VXDRV] Warning: CP has not retired a command in 10s`（启动噪声，之后自行恢复），以及运行器缺 SIGKILL 兜底（桩测试：硬杀时丢尾部日志且不写 result）——后者不影响本轮两次成功运行，但已记入 `A-ACCEPTANCE.md` 的 N2。

## 5. 证据

| 文件 | 内容 |
|---|---|
| `A/run_question.py` | 通用入口（本轮与 C 包共用同一份，未改动） |
| `A/runs/A-q0/` | meta、run.log、timings.json、result.json、ramulator.stats.log |
| `A/runs/A-q3/` | 同上 |
| `A/A-run.txt` | 两次运行的 rc 与结束时间 |
