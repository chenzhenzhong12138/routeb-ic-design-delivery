# T9 · 任务包 B 报告 —— GPU 设备内分段计时 + RTLSIM 来源核对

- 日期：2026-11-20 22:37–22:45 (+08:00)
- **结论：PASS（分段计时打通，q0/q3/q9 输出逐字节不变）+ 来源核对 PARTIAL（构建收据缺 3 环）**

---

## 1. 分段计时：怎么做的

1. 从每题自己的 `native_nano.cu` 复制一份（**不覆盖交付**），只加三类代码：
   - 读设备 cycle CSR（`mcycle`=0xB00 / `mcycleh`=0xB80，双读防撕裂）；
   - `mini_native_generate` 入口记 `gen_start`，每步 `result->tokens[count++]=best` 之后记 `step_cycle[step]`，退出前记 `gen_end`；
   - host 端在原有 token 打印**之后**追加 `STUDENT_NATIVE_STEP_CYCLE` / `STUDENT_NATIVE_GEN_CYCLE` 两行。
2. 用 T7 记录的 `cucc` 命令重编（补两个 T7 未遇到的环境缺口：`clang++` 别名、链接时需要 `-l:libOpenCL.so.1`）。
3. 每题一个二进制（因为**提示词是编译期常量**，不是从镜像读的）：q0 `native_nano_instr`、q3/q9 `native_nano_instr_03/09`。

源码：`B/native_nano_instr_00.cu`、`B/native_nano_instr_03.cu`、`B/native_nano_instr_09.cu`（父版 `B/native_nano_base_00.cu`）。

## 2. 结果（设备内，单位 cycle）

| 题 | 步数 | **首 token（设备）** | 逐 token 间隔 | 生成结束 | PERF cycles | PERF 相对 T8 基线 | 插桩开销 |
|---|---:|---:|---|---:|---:|---:|---:|
| q0 | 4 | **3,663,144** | 950,222 / 974,358 / 996,192 | 6,584,503 | 6,690,035 | 6,689,926 | **+109（+0.0016%）** |
| q3 | 7 | **4,294,979** | 980,214 / 998,248 / 1,023,397 / 1,044,532 / 1,071,510 / 1,093,981 | 10,507,385 | 10,612,936 | 10,558,041 | **+54,895（+0.52%）** |
| q9 | 5 | **6,057,403** | 1,037,696 / 1,068,264 / 1,087,034 / 1,015,660 | 10,366,648 | 10,472,386 | 10,474,240 | **−1,854（−0.018%）** |

读法：

- **单调**：每题 `step_cycle` 严格递增、末步等于 `gen_end − 误差`，步数与 `count` 一致（4 / 7 / 5）。
- **设备首 token 与主机可见延迟不是一回事**：设备侧 q0 首 token 占整段 55.6%（q3 40.9%、q9 58.4%）；主机侧仍只有进程结束时刻（T8 D 已证：一次 kernel，host 看不到中间）。**本轮第一次把「首 token」从不可测变成可测**，但它是设备计数，不是主机延迟。
- **插桩开销不稳定**：q0 几乎为零、q3 +0.52%、q9 反而 −0.018%。原因：插桩改变了代码布局与调度，q3 的 7 步路径受影响最大。→ 结论：**分段计数必须在插桩版上读，整段对照仍用未插桩版**（与 D 的方法一致）。

## 3. 输出一致性（逐字节）

| 题 | token/hidden/logits 行数 | 与冻结 SimX 记录逐字节 |
|---|---:|---|
| q0 | 4 | ✅ |
| q3 | 7 | ✅ |
| q9 | 5 | ✅ |

脚本与结果：`B/B-lines-diff.txt`、`B/B-lines-diff.json`。即：**插桩没有改变任何输出位**。

## 4. RTLSIM 来源核对（只读）

| 项 | 实际 | 判定 |
|---|---|---|
| 工具版本 | `build.log`：`/tmp/routeb-verilator/bin/verilator --build --exe …`；`status.json`：`Verilator 5.050 2026-07-01` | 与课程 GPU 5.050 口径一致（T8 B 已核 `fb2cc573…/40a25f22…`；注意该"课程要求"页是项目自建汇总页，非第三方原件） |
| 配置 | `-DVX_CFG_XLEN=32 -DNUM_CORES=1 -DNUM_WARPS=2 -DNUM_THREADS=4 -DFPU_TYPE=STD -DTCU_TYPE_TFR -DNDEBUG -DPERF_ENABLE`、`VM_TRACE=0` | 与 T8 冻结配置一致 |
| 源码 | Vortex `b8c5a243…`（T8 B 已核），全部源路径指向 `C:\Users\Camellia\…` 旧根 | 源码可追，但**构建时工作树是否 dirty 无记录** |
| 产物 | `librtlsim.so` `81028deb…`、`libvortex-rtlsim.so` `83114d4c…` | 与 `status.json.artifacts` 一致；课程快照 0 命中 |
| **缺的三环** | ① `/tmp/routeb-verilator` 已不存在，无法证明当时指向 5.050 的那份归档（只能由 `run_gpu_adapter_tb.py:5` 的 symlink 推断）；② 无 `verilator --version` 落盘、无当时二进制 SHA；③ 无源码树 commit+dirty 标记 | **来源绑定不成立** |

**最小重建路径**（下一轮可直接执行）：
```bash
ln -s "$R/9-GPU复现/tools/verilator" /tmp/routeb-verilator     # 5.050
/tmp/routeb-verilator/bin/verilator --version > receipt.txt     # 落版本
sha256sum /tmp/routeb-verilator/bin/verilator >> receipt.txt
git -C "$R/9-GPU复现/vortex" rev-parse HEAD >> receipt.txt; git -C … status --porcelain >> receipt.txt
# 重放 build.log 里那条 make -C …/sim/rtlsim 命令，产出新 librtlsim.so 后比对 81028deb…
```
只有新产物 SHA 与 `81028deb…` 相同时，才可声称"同源可重建"；不同则说明旧产物来自另一份源码/工具，需保留为"不可追溯的既有产物"。

## 5. 证据

| 路径 | 内容 |
|---|---|
| `B/runs/B-q00|B-q03|B-q09/` | meta、run.log（含 STEP_CYCLE 行）、ramulator.stats.log |
| `B/native_nano_instr_*.cu` | 三个插桩源码（可直接重编） |
| `B/B-lines-diff.*` | 与冻结记录的逐字节比对结果 |

## 6. 失败/边界

- 首次尝试直接跑 q3 时发现：**每题的提示词是编译期常量**（`COURSE_NANO_PROMPT_TOKENS`），用 q0 的二进制喂 q3 的镜像仍会答 q0。→ 必须每题单独编插桩版（本报告已按此做）。
- `[VXDRV] CP has not retired a command in 10s` 在三次插桩运行中都出现，随后自行恢复；**不是挂死**，但会让墙钟多 10 s，也让"看似卡住"的误判风险升高。
- 插桩版不作为整段性能口径（见 §2 开销不稳定）。
