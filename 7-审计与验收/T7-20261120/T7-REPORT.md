# T7 · q0 GPU Nano baseline 单条 RTLSIM 定标报告

- 日期：2026-11-20（+08:00）
- 角色：实现员（只跑 q0 baseline 一条；不改交付源码/二进制/镜像，不做优化变体）
- 前置：T6 P0 因缺 `libOpenCL.so.1` 在**进程启动前**失败（`exit=127`），仿真从未开始
- **结论：PASS** —— exit=0，token 序列 **23,52,109,4**，日志含真实 RTLSIM 目标计数 `PERF: instrs=672329, cycles=6689926, IPC=0.100`
- 定位：依赖在 WSL 内**已通**（官方 ocl-icd 包解包，未装系统）；q0 单条墙钟 **51.1 s**（含 3.5 s kernel 编译）

---

## 1. 本轮两件事

| 任务 | 结果 | 位置 |
|---|---|---|
| 1. 环境核对 + 补 `libOpenCL.so.1` + 本轮 pocl.icd | **RESOLVED** | `env/ENV-CHECK.md` |
| 2. 实跑 q0 baseline + 独立验收 | **PASS** | `runs/q0-20261120T1802/`、`ACCEPTANCE.md` |

判据在启动前写进 `BUDGET.md`（18:49），运行在 17:50 之后开始，顺序可核。

---

## 2. 判据核对

| 判据（BUDGET.md 冻结） | 结果 | 原始证据 |
|---|---|---|
| 进程 `exit=0` | **是** | `result.json`: `{"exit":0,"timed_out":false}`；`meta.txt`: `exit=0` |
| token 序列恰为 23,52,109,4 | **是** | `run.log`: `step=0..3 token=23,52,109,4` |
| 日志含真实 RTLSIM 目标计数 | **是** | `run.log`: `PERF: instrs=672329, cycles=6689926, IPC=0.100` |
| 未超时 | **是** | 预算 5400 s，实际 51.5 s，`timed_out=false` |

**归因四选一**：全部排除 —— 不是库加载（已过）、不是设备初始化（平台枚举成功）、不是超时、不是回读（token/hidden/logits 全部落盘）。

---

## 3. 四次运行（同一命令，逐次收窄）

| # | run id | exit | 墙钟 | 停在哪一阶段 | 原因 |
|---|---|---|---|---|---|
| 1 | `q0-20261120T1749` | 2 | 2.892 s | **kernel 编译**（设备已初始化） | `env: '…/llvm-vortex/bin/clang': No such file or directory` |
| 2 | `q0-20261120T1754` | 2 | 3.052 s | **kernel 链接** | `clang: error: invalid linker name in argument '-fuse-ld=lld'` |
| 3 | `q0-20261120T1759` | 0 | 51.096 s | 完整 | 首次成功（无 LD_DEBUG） |
| 4 | `q0-20261120T1802` | 0 | 51.512 s | 完整 | **验收运行**（同命令 + `LD_DEBUG=libs`，用于证明后端真身） |

第 3、4 次**逐位同结果**：tokens 相同，`cycles=6689926` 相同 —— 说明运行可重复，且 LD_DEBUG 不改变行为。

两个新缺口都属**打包缺别名**，不是本机环境问题：

- 交付的 `llvm-vortex/bin` 只有 `clang-20`，没有 `clang`；pocl-vortex 按 `$LLVM_PREFIX/bin/clang` 直接调用。
- 同目录只有通用 `lld`（按 argv[0] 分派），没有 `ld.lld`；`POCL_VORTEX_LDFLAGS` 写死 `-fuse-ld=lld`。

修法：在交付**之外**建 `~/t7-q0/shim/llvm`（`clang -> clang-20`、`ld.lld -> lld`，其余目录 symlink 回交付），`LLVM_PREFIX` 指向它。交付零改动。

---

## 4. 运行环境（可复算）

| 项 | 值 |
|---|---|
| 发行版/内核 | Ubuntu 24.04.5 LTS (noble)，6.18.58.1-microsoft-standard-WSL2，x86_64 |
| 后端 | `VORTEX_DRIVER=rtlsim`（不是 SimX） |
| 二进制 | `native_nano` = d1fa240e…f4090b（与 T6、与 status.json q0 原物一致） |
| 镜像 | `image.bin` = 8f27d85e…8606c0 |
| RTLSIM 库 | `librtlsim.so` = 81028deb…dc0e8c；`libvortex-rtlsim.so` = 83114d4c…3a11cf |
| OpenCL loader | 本轮解包的 ocl-icd 2.3.2-1build1（`4f604bad…0b33a`），`LD_LIBRARY_PATH` 注入 |
| ICD | `~/t7-q0/icd/pocl.icd`（`60bcb8cd…ec02b`）→ `tools/pocl/lib/libpocl.so.2.14.0` |
| CONFIGS | thread=4 warp=2 core=1 cluster=1 socket=1（与 nano 一致，沿用 T6 未重编） |
| env 来源 | T6 `P0-make-n-run-rtlsim.txt` 第 7 行回放；仅改 `OCL_ICD_VENDORS`、`LD_LIBRARY_PATH`、`LLVM_PREFIX` |
| 命令 | `native_nano image.bin`，参数与 T6/SimX 同 |

---

## 5. "真的是 RTLSIM 吗"——后端证据

不能只凭 `VORTEX_DRIVER=rtlsim` 这个环境变量下结论，本轮加了装载轨迹（`runs/q0-20261120T1802/lddebug.*`）：

```
calling init: /mnt/d/…/9-GPU复现/rtlsim-optimization/libvortex-rtlsim.so
find library=librtlsim.so [0]; searching
  trying file=/mnt/d/…/9-GPU复现/rtlsim-optimization/librtlsim.so
calling init: /home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu/libOpenCL.so.1
```

- 进程确实 dlopen 了 `libvortex-rtlsim.so` 与 `librtlsim.so`，路径都在 `rtlsim-optimization`；
- 全部 lddebug 里**没有** simx 相关库；
- 反证一：`[VXDRV]` 字符串只在 `libvortex.so` 里（13 处），两个 rtlsim 库里是 **0** 处；而 SimX 历史日志 `execute.log:89-93` 有**完全一样**的 `[VXDRV]` 块 —— 所以这段告警**不能**当作「走了 RTL」的证据，它只是运行时 CP 轮询的诊断（独立验收员据此纠正了本轮初版报告的这一句）。

**证明边界**：装载与构造器执行可证（pid 406 与 run.log 的 TID 406 同一进程）；「PERF 里的 cycles 由 Verilator 模型递增」这一步未直接证明，只能由「插件 NEEDED librtlsim.so + 未定义符号是 vortex::Processor::run/attach_ram/dcr_read + 全程无 simx + ramulator 存储统计（memory_system_cycles=6,693,617）」间接支撑。要闭合需要波形或模拟器侧计数器。

---

## 6. 与 SimX 同二进制对照

| 项 | SimX（历史） | RTLSIM（本轮） | 差 |
|---|---|---|---|
| instrs | 672,329 | 672,329 | **0** |
| cycles | 6,688,203 | 6,689,926 | +1,723（**+0.0258%**） |
| IPC | 0.101 | 0.100 | 舍入后 0.001 |
| tokens | 23,52,109,4 | 23,52,109,4 | 一致 |
| 墙钟 | 765.7 s（12 题） | 51.1 s（单条） | 不可直接比 |

读法：**指令数完全相同**说明软件路径一致；**周期数只差 1,723（0.026%）**符合「SimX 是功能/近似周期模型、RTLSIM 是逐周期 RTL」的预期形态。这**不能**证明两者对每个事件都等价，也不能把本轮的 51 s 当作性能证据（rubric 明确禁止用墙钟替代目标周期）。

---

## 7. 证据清单（`7-审计与验收/T7-20261120/`）

| 文件 | 内容 |
|---|---|
| `BUDGET.md` | 运行前写定的 5400 s 预算、判停方式、三条成功判据 |
| `env/ENV-CHECK.md` | 任务 1 全文：资产复核、deb 取得与 SHA 对账、icd、ldd、平台探针、两处工具链缺口 |
| `env/ocl-icd-libopencl1_2.3.2-1build1_amd64.deb` | 官方包原件（38,530 B） |
| `env/apt-Packages-entry.txt` | apt 索引原文（含 SHA256，用于对账） |
| `env/libOpenCL.so.1.0.0` / `env/pocl.icd.t7` | 实际加载的 loader 与本轮 icd 副本 |
| `env/ldd-*.txt` | native_nano / libCHIP / libvortex-rtlsim 的 ldd |
| `env/opencl-platform-probe.txt` | `clGetPlatformIDs rc=0 num_platforms=1` |
| `env/run-q0*.sh` | 四次运行的完整脚本（含全部 env 导出） |
| `runs/q0-20261120T1749|1754|1759|1802/` | 每次的 `run.log`、`meta.txt`、`result.json`、`ramulator.stats.log`；1802 另含 29 个 `lddebug.*` |
| `MANIFEST.raw.sha256` | 文档写定前对 `env/`+`runs/` 的冻结清单 |
| `status.json` | 机器可读状态（`status=PASS`） |
| `ACCEPTANCE.md` | 独立验收员报告 |

---

## 8. 独立验收

独立验收员（非实现者）复核后给出 **ACCEPT_WITH_NOTES**，无否决理由；全文见 `ACCEPTANCE.md`。其独立复算与本报告一致：exit=0、tokens 23,52,109,4、instrs 672,329、cycles 6,689,926、墙钟 51,512 ms；五项资产 SHA 与 T6 `bindings` 全等；deb `6d9802…` 与 noble main/universe 两处索引一致且确认未安装；`lddebug.406` 证实只装载了 `librtlsim.so` 与 `libvortex-rtlsim.so`、全程零 simx；`STUDENT_NATIVE_*` 六行与 SimX **逐字节相同**（含 hidden/logits 十六进制）。

它要求显式声明的三条：

1. **验收运行走了 chipStar 模块缓存**（`Loaded from cache, kernel compilation took 2.837 s`），而 T1759 是 `No rtdevlib imports, building directly` 的全新构建（3.461 s）。两条结果逐位相同，所以缓存不影响数值，但「51 s 里有 3.5 s 编译」这个分解只对 T1759 成立。
2. `[VXDRV]` 行不是后端证据（见 §5 反证一）。
3. 交付自带的 `9-GPU复现/rtlsim-optimization/status.json` 明确 `formal_eligible=false`，理由是 `Verilator 5.050` 与课程锁定版本不同、且 mapped physical/protocol qualification 未建立。**因此本轮只能作开发期定标，不能当正式评分口径。**

## 9. 已知瑕疵

1. **meta.txt 自述标签错**：后三次运行（1754/1759/1802）的 `meta.txt` 都写着 `(attempt 2)` —— 生成 v2 脚本时只改了注释头，没改 `echo` 行，v3/v4 又沿用了它。run id（时间戳）、开始/结束时间、SHA 全部正确，标签纯属文案；原始日志保持原样未改，此处明示以便复核。
2. **q0 的 `[VXDRV] Warning: CP has not retired a command in 10s`**：第一次提交后 10 s 没有 CP 退役，随后自行恢复并跑完。观测到但**未定位**：可能是 RTLSIM 模型首次装载/映射的固定开销（首条命令耗时显著高于后续）。本轮不改参数、不重跑验证，留作下一轮的检查点。
3. **墙钟不构成性能结论**：51.1 s 是「WSL + Verilator + 主机 CPU」的墙钟，rubric 明确不能替代目标性能；只能用于排规模预算。
4. **单条外推有限**：q0 只覆盖 4 个生成步、1 个问题；12 题、81 步的规模、TTFT/decode 拆分本轮都未测。
5. **run id 不是时间戳**：`q0-20261120T1802` 里的 1802 是脚本里硬编码的目录名，真实开始是 17:59:07，比 id 早 3 分钟（甚至早于「1802」这个时刻）。以 `meta.txt` 的 `start_local/end_local` 为准。
6. **仿真器版本口径**：本轮用的是 `9-GPU复现/rtlsim-optimization` 预编译的 RTLSIM，自带 status.json 记录 `Verilator 5.050` 且 `formal_eligible=false`（与课程锁定版本不同）。这是复用既有资产的必然结果，不影响「通路已通」，但影响「能不能拿它记分」。

---

## 10. 边界

- 只跑 q0 baseline 一条，未跑其他 11 题，未做任何优化变体；
- 未改交付源码/二进制/镜像，未 `apt install`，未 `make run-rtlsim`，未重编 Verilator；
- 交付自带的 `pocl.icd` 与 T6 日志均保持原样；
- 本轮新增只在 `~/t7-q0`（WSL 实验目录）与 `7-审计与验收/T7-20261120/`（证据目录）。

---

## 11. 下一轮入口

- 命令入口：`7-审计与验收/T7-20261120/env/run-q0-v4.sh`（把它复制成 v5，只改 `OUT` 与题号即可）
- 环境入口：`~/t7-q0/{deps/ocl-icd, icd, shim/llvm}` 三件套仍在，无需重下包
- 若要在 12 题规模定标：先给 q0 加 TTFT/decode 分界日志（当前日志只有 step 级 token 与全局 PERF），否则 12 题只能给出整会话周期，无法填 rubric 的 P1/P2/P3 主指标