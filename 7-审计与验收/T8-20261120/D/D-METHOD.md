# T8 · 任务包 D —— 怎么量提速（基线测量方法）

- 日期：2026-11-20 21:40 (+08:00)
- 输入：A 包 q0/q3、C 包 12 题（同二进制、同镜像、同环境）
- **结论：三个边界里只有「整段」现在能测；「到首 token」和「逐 token 间隔」在现有冻结二进制上测不到**，原因是生成是**单次 kernel**，不是在 host 端一步步跑。

---

## 1. 三个边界的可测性

| 边界 | 现在能否测 | 证据 | 说明 |
|---|---|---|---|
| 到首个 token（TTFT） | **不能** | 主证据：`native_nano.cu:610-624`（一次 launch → `cudaDeviceSynchronize()` → 回读 → 循环打印）；旁证：`A/runs/A-q0/timings.json` 里 4 条 token 行全部落在 50.9 s 附近 | 生成在 kernel 内部一次跑完，host 端在任何 token 出现前无法观测；「首 token 时刻」等于整段结束时刻 |
| 逐 token 间隔 | **不能** | 同上 | 打印是同步之后的 `for(step)` 循环，不是边算边打；相邻 token 之间没有可观测的 host 事件 |
| 整段结束 | **能** | 每份 `run.log` 的 `PERF: instrs=…, cycles=…` + `result.json.wall_s` | 目标周期（设备侧）+ 墙钟（主机侧）都有 |

源码依据（`8-本轮实验/Nano冻结问题GPU目标-20261108/00/kernel-source-and-binary/native_nano.cu`）：

```c
native_nano_kernel<<<1,1>>>(...);                 // 一次 launch，内部跑完所有步
native_check(cudaDeviceSynchronize(),"synchronize");
cudaMemcpy(result, device_result, ...);           // 结果整块回读
printf("STUDENT_NATIVE_GPU status=%d count=%u\n", ...);
for (step...) { printf("STUDENT_NATIVE_TOKEN step=%u ..."); }   // 循环打印，不是边算边打
```

> 所以「用日志行到达时刻当 TTFT」在本项目**不成立**：它测到的是「整个会话跑完的时刻」。本条推翻了「日志里有逐 token 时间戳」的直觉假设。

> **采集方法警告（独立验收 N1）**：`timings.json` 的 `t` 是**读到时刻**，不是**写出时刻**——reader 用 `read(4096)` 阻塞到满 4 KiB 或 EOF，导致大部分行共享同一时间戳。因此本文件**不把 timings 当证据**，只用源码推导；若要精确 host 侧时刻，需要按行 `readline()` 且子进程逐行 flush。

## 2. 现在能量什么

| 指标 | 口径 | 取值方式 | 稳定性 |
|---|---|---|---|
| 整会话目标周期 | 设备，一次 kernel launch 的 total cycles | `PERF: cycles=` | q0 在 T7 与 T8 两次运行都是 **6,689,926**，逐位可重复 |
| 整会话指令数 | 设备 | `PERF: instrs=` | 同上，672,329 |
| 墙钟 | 主机，含启动/编译/等待 | `result.json.wall_s` | 受缓存影响，±4% 内可复现 |
| 每步平均周期 | 推导：cycles / steps | 计算 | 只作粗排预算，不是 TTFT |

> **实现遗留（验收提醒）**：`result.json` 里仍有 `ttft_wall_s` 与 `token_wall_s` 两个字段，它们直接来自上面的读侧时间戳，**是伪影**。本文件不采用；任何下游引用 result.json 时必须忽略这两个字段（只认 `wall_s`、`cycles`、`instrs`、`cache_hit`）。

## 3. 计数里包含什么

- **cycles/instrs（设备）**：只含这一次 kernel launch 在 RTLSIM 里执行的周期与指令，**不含** host 端的镜像读取、ICD 初始化、kernel 编译、进程启动退出。
- **墙钟（主机）**：含以上全部。用 12 题做线性拟合可以把它拆开：

```
wall(s) ≈ 6.78 + cycles / 149,560        （12 点，最大相对残差 4.2%）
```

即：**固定开销约 6.8 s**（进程启动 + 设备初始化 + kernel 编译或缓存装载 + 收尾），其余按 ~15 万 cycles/s 增长。缓存命中与否只影响这 6.8 s 里的编译段（命中约 2.8–3.6 s，未命中约 3.5 s，差别很小，因为本题 kernel 很小）。

## 4. 12 题给的规模关系（供排预算）

```
cycles ≈ -2,313,749 + 700,267 × prompt_tokens + 1,167,712 × generated_steps   （最大相对残差 3.96%）
```

- 每多 1 个 prompt token ≈ +0.70 M 周期；每多 1 个生成步 ≈ +1.17 M 周期。
- 12 题实测区间：5.37 M（q2，4 步）到 18.48 M（q6，11 步）；总 132.6 M。
- 该拟合只用于**估预算**，不能替代逐题实测：同 prompt 长度、同设备代码但不同输入内容，cycles 仍有 **≤0.2%** 的差异（q3/q4/q5 极差 0.073%、q0/q1 0.177%、q9/q10 0.195%，见 `C/C-ACCEPTANCE.md` §3）；拟合的 3.96% 是**整组残差**，不是同题波动。

## 5. 基线测量方法（本轮固定下来，后续优化对照照此执行）

1. **主指标**：同题、同二进制、同镜像、同环境下的 `PERF: cycles`（整会话）。这是唯一与「目标」绑定、且逐位可重复的量。
2. **辅指标**：`PERF: instrs`、IPC。
3. **墙钟**：只用于排测试预算与判断是否卡死，**不得**作为加速比分子（rubric 明确禁止用墙钟/主机速度替代目标性能）。
4. **必须同时记录**：题号、binary SHA、image SHA、`VORTEX_DRIVER`、chipStar 缓存命中、退出码。
5. **对照规则**：同题同输入下，报两个数并写清定义——**周期比 = 优化后 cycles ÷ 基线 cycles**（<1 表示更快）；**加速比 = 基线 cycles ÷ 优化后 cycles**（>1 表示更快）。跨题不可比，跨二进制不可比。

## 6. 下一轮要加什么计数（才能给出 TTFT / 逐 token）

只有一个方向：**在 kernel 内部按步取时间戳**，因为 host 端看不到中间态。具体做法（需要重编 kernel，本轮冻结二进制做不到）：

1. 在 `mini_native_generate` 的每步末尾读设备 cycle 计数器（Vortex 的 `mcycle`/perf CSR，或 runtime 暴露的 `vx_cycles()`），把「本步结束时的 cycle」写进 `mini_native_result` 的新字段数组；
2. host 端打印 `STUDENT_NATIVE_STEP_CYCLES step=… cycle=…`；
3. TTFT = 第 0 步结束 cycle（prefill 完成）；逐 token 间隔 = 相邻两步 cycle 差；整段 = `PERF: cycles` 交叉校验；
4. 若拿不到设备侧 CSR，退而求其次：把 `mini_native_generate` 拆成「prefill kernel + 每 token 一个 decode kernel」，用 launch 边界 + SimX per-launch 统计近似——但那是 SimX 口径，不能计分。

**在加上这一层之前，本项目的「提速」只能报整会话周期，不能报 TTFT/解码。**

## 7. 对 q0、q3 的验证数字

| 题 | 步数 | cycles | 每步平均 | 墙钟 | 墙钟/周期 |
|---|---:|---:|---:|---:|---:|
| q0 | 4 | 6,689,926 | 1,672,482 | 51.006 s | 7.63 µs/千周期 |
| q3 | 7 | 10,558,041 | 1,508,292 | 75.070 s | 7.11 µs/千周期 |

两题的「每步平均周期」差 10%，说明**步与步不等价**（prefill 步比 decode 步贵），进一步说明「用总周期除以步数」只能当粗估，不能当 TTFT/解码指标。
