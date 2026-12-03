# T7-20261120 独立验收（Route B / GPU Nano q0 单条 RTLSIM 定标）

验收人：独立验收员（非实现者，本轮只新建本文件，未改动任何既有文件）
验收时间：2026-11-20 18:0x–18:1x (+08:00)，WSL Ubuntu-24.04.5 LTS (noble, amd64)

## 结论

**ACCEPT_WITH_NOTES** — 三条冻结的成功判据全部独立复现（exit=0、token 恰为 23,52,109,4、PERF 行 instrs=672329/cycles=6689926），且冻结资产 SHA、deb 来源、RTLSIM 装载轨迹均可独立复算一致；但证据链存在标签/冻结时点类瑕疵（meta 的 "attempt 2" 自述、run id 与真实起始时间不符、首版 MANIFEST 未覆盖两个后加文件、验收运行走了 kernel 缓存），故记有条件通过而非无条件 ACCEPT。

## A–H 逐条判定

| 项 | 判定 | 关键数字 / 我实际做的事 |
|---|---|---|
| A 完整性 | **PASS（附注）** | 以 18:07:36 重新冻结的 `MANIFEST.sha256`（69 条目）执行 `sha256sum -c` → **69/69 OK, rc=0**；`MANIFEST.raw.sha256`（66 条目，scope=env/+runs/）→ **66/66 OK**。首版 MANIFEST（18:00:50，64 条目）当时也 64/64 OK，但**未覆盖** `env/ENV-CHECK.md`(18:03:06) 与 `env/opencl-platform-probe.txt`(18:02:05)——两文件在首版冻结之后才出现。清单内唯一非文件行是首部注释行（`# frozen …`）。 |
| B 资产身份 | **PASS** | 独立 `sha256sum` 五项全部等于声称值：native_nano `d1fa240e…f4090b`(141,840 B)、image.bin `8f27d85e…8606c0`(1,066,432 B)、librtlsim.so `81028deb…dc0e8c`(2,138,824 B)、libvortex-rtlsim.so `83114d4c…3a11cf`(107,528 B)、交付 pocl.icd `dcf1af22…f4300d9`(116 B)。与 T6 `P0-status.json` 的 `bindings` 逐字相同；五者 mtime 均为 **2026-11-19**（本轮之前）。交付 pocl.icd 内容经 `od -c` 确认仍是 `/mnt/c/Users/Camellia/Desktop/…`（陈旧路径未改写）。 |
| C 依赖来源 | **PASS** | deb `6d98029b…5839b`，38,530 B，`dpkg-deb -f` → Package ocl-icd-libopencl1 / Version **2.3.2-1build1** / Architecture **amd64**；WSL 本地 apt 索引 `/var/lib/apt/lists` 中 noble **main 与 universe 两条**原始条目 SHA256 与 Size 均与 deb 完全一致。独立重解包到 `/tmp/t7verify` 得 `libOpenCL.so.1.0.0` = `4f604bad…b33a`（与 env 副本同哈希，ELF 64-bit x86-64，BuildID d2452d21c3…）。未安装：`dpkg -l` 无输出、`dpkg-query` 报 not installed、`ldconfig -p | grep -i opencl` 无输出；`find / -xdev` 只有 `~/t7-q0/deps/ocl-icd/` 下的解包副本。`env/pocl.icd.t7` 114 B 单行、以 \n 结尾、UTF-8 中文路径，SHA `60bcb8cd…ec02b`，指向真实 `…/tools/pocl/lib/libpocl.so.2.14.0`；实时文件 `~/t7-q0/icd/pocl.icd` 同哈希同内容。发行版 = Ubuntu 24.04.5 LTS noble amd64。 |
| D 运行结果 | **PASS** | `runs/q0-20261120T1802`：exit=**0**（meta/result.json/progress.txt 三处一致）、start 17:59:07 → end 17:59:59 (+08:00)，**wall_ms=51,512**（≈51.5 s）、`timed_out=false` 且 rc≠124（外层预算 5,400 s，仅用 0.95%）；token 序列 **23,52,109,4**，`STUDENT_NATIVE_GPU status=0 count=4`、`GPU_COMPLETE count=4 p1=1 p2=3 p3=18`；PERF **instrs=672329, cycles=6689926, IPC=0.100**。meta 的 bin/img SHA 与 B 条一致。首成功运行 T1759：wall_ms=51,096，token 与 PERF 行**逐字节相同**（下条）。 |
| E 后端真伪 | **PASS（限定）** | 31 个 `lddebug.*` 中**只有 pid 406 一个进程**装载了后端库，且 pid 406 正是 run.log 的 TID 406：`lddebug.406:1109 calling init: …/rtlsim-optimization/librtlsim.so`、`:1112 calling init: …/rtlsim-optimization/libvortex-rtlsim.so`，解析路径经 `trying file=` 两跳后落在 `rtlsim-optimization/` 目录。全部 trace 中 `simx` 零命中；`readelf -d libvortex-rtlsim.so` 的 NEEDED 含 `librtlsim.so`，其未定义符号为 `vortex::Processor::run/attach_ram/dcr_read`，即"设备插件 → Verilated 模型"的调用面。反证：`[VXDRV]` 字符串只存在于 **libvortex.so**（13 处），两个 rtlsim 库里为 **0**；SimX 历史日志 `execute.log:89–93` 有**完全相同**的 `[VXDRV]` 块 → 该块是运行时驱动的 CP 轮询告警，**与后端无关、不能证明走 RTL**；真正的后端证据是装载/初始化轨迹 + 无 simx + `librtlsim.so` 被链接。佐证：`ramulator.stats.log` 有真实存储统计（memory_system_cycles 6,693,617、读 15,644、写 2,724、row_hits 9,112、HBM2/FRFCFS）。**证明边界**：装载+构造器执行可证；PERF 计数由运行时读取设备计数器打印，轨迹本身不证"这些数字由 Verilator 模型产生"（该点靠上面的符号/依赖关系与 ramulator 统计间接支撑）。 |
| F 对照 SimX | **PASS（旁证）** | SimX 同二进制 `execute.log:101` = instrs **672,329** / cycles **6,688,203**；RTLSIM = 672,329 / **6,689,926**：指令数**完全相同（Δ=0, 0.000%）**，周期数 **Δ=+1,723 = +0.0258%**，IPC 0.101 vs 0.100（0.10052 vs 0.10050 的舍入差）。更强：把 `STUDENT_NATIVE_*` 六行（status/4×token+hidden+logits/COMPLETE）与 SimX 逐行 `diff` → **除 PERF 行外完全一致**，即 RTLSIM 与 SimX 的 hidden/logits 十六进制逐位相同。**能作为旁证**：同一二进制在同一功能负载下给出等价数值结果、周期量与 SimX 同量级且差 0.03%，符合"真实 RTL 时序模型 vs SimX 功能/时序模型"的预期关系。**不能排除**：一个被标定到 SimX 的非 RTL 时序壳层也能造出同样的对齐；也不能替代物理/时序签核——`rtlsim-optimization/status.json` 自述 `formal_eligible=false`（Verilator 5.050 非课程锁定版本、"mapped physical/protocol qualification not yet established"）。 |
| G 证据链瑕疵 | **PASS（有瑕疵，见下节）** | 1) T1754/T1759/T1802 的 meta 第 1 行都写 `(attempt 2)`；实际为 attempt 2/3/4（脚本头注释与 OUT 名可证），v4 脚本把该字符串硬编码；2) run id `T1802` 与 meta 真实起始 17:59:07 不符（id 是脚本第 11 行硬编码的 OUT 名，比真实开始晚 3 min，甚至晚于结束时刻），id 不是时间戳；3) 验收 run 缺 `No rtdevlib imports`/`Program LOG for device #0` 两行、多出 `Loaded from cache`，编译 2.84 s vs T1759 3.46 s（chipStar 缓存），即非全新构建；4) 首版 MANIFEST 生成于 18:00:50，未覆盖 18:02:05 / 18:03:06 才出现的两个 env 文件；5) 成功运行里仍打 `[VXDRV] … nothing is executing`（SimX 同样有），易被误读为挂起；6) run 目录 mtime 被拷入 D: 时重置（17:58:24 / 18:00:49），且全交付有 158 个文件 mtime 为 2026-11-20（批量复制），**mtime 不能用于"未改动"举证**，只能靠哈希。以上 1–2、4–6 为标签/卫生问题，3 为缓存效应，均不影响三条判据与数值结论。 |
| H 边界 | **PASS（长尾 NOT_CHECKED）** | `~/t7-q0/out` 下只有 4 个目录、全为 q0（1749/1754/1759/1802），无 q1…q11、无优化变体；两个失败尝试 exit=2（分别缺 `clang` 名字、缺 `ld.lld`），未跑过其它题。T6 目录 6 个文件完整仍在（16:18）。六项冻结资产与 T6 bindings 完全同哈希，交付 pocl.icd 未被改写。**NOT_CHECKED**：交付源码树的逐文件"未改"因全盘扫描超时未穷尽（已确认被扫描到的 2026-11-20 mtime 文件为无关旧实验/文档，未见冻结资产），且源码改动对本轮数值无可观测影响。 |

## 我独立复算的 SHA / 数值

| 对象 | SHA256（我算的） |
|---|---|
| native_nano | `d1fa240e466d31f5475b086107d0ce9e96ee57582217a92075babeb962f4090b` |
| image.bin | `8f27d85e2e1c9abd62415c42e7e65bdac3d34589de6c91a33a3e7240dd8606c0` |
| librtlsim.so | `81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c` |
| libvortex-rtlsim.so | `83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf` |
| 交付 pocl.icd（未改） | `dcf1af2225ad0f796ac7d86aa60c4d8787f0d6e1965f3c09f0accb1b7f4300d9` |
| ocl-icd deb | `6d98029b06335bc23166834719ac5e697bcb4a136b40eebc263dfe481e05839b` |
| libOpenCL.so.1.0.0（重解包） | `4f604bad7420b753bad559186002c58064d5c97813b107ea11c249fb1820b33a` |
| env/pocl.icd.t7 | `60bcb8cd8ad25ae72ed402d59b337d9f8fc73a89e3e0c14761bcd7b7e5aec02b` |
| libpocl.so.2.14.0（附带核对） | `c9cbeaf7c92ab72757315d94d70f3217fc471439ff856e3b664167c6eea59814` |
| libCHIP.so（附带核对） | `1ecdc073315c5f41f995828efd97c0c8150b7b990329cf228e60c56ef8c53ddd`（35,588,008 B） |

数值：exit=0；wall 51,512 ms（T1759 51,096 ms）；tokens 23,52,109,4；instrs 672,329（与 SimX 相同）；cycles 6,689,926（SimX 6,688,203，Δ+1,723/+0.0258%）；IPC 0.100；ramulator memory_system_cycles 6,693,617（比 PERF cycles 高 3,691，+0.055%）；token hidden/logits 与 SimX 逐位相同。

## 瑕疵与对结论的影响

- **不影响结论**：attempt 标签写错（v2–v4 meta 均写 attempt 2）、run id 非时间戳、`[VXDRV]` 告警、mtime 被批量复制重置、首版 MANIFEST 漏两个后加文档（已由 18:05:20 raw 与 18:07:36 全量重冻结覆盖，两版现均 100% OK）。
- **需在报告里显式声明**：① 验收运行走了 chipStar 模块缓存（非从零构建）；② 后端"真实性"上限是"进程确实装载并初始化了 Verilator 的 rtlsim 插件且全程无 simx"，`[VXDRV]` 行**不能**作为 RTL 证据；③ 交付自带 `rtlsim-optimization/status.json` 明确 `formal_eligible=false`。
- **不构成否决**：无任何迹象表明数值被伪造——相反，两条独立运行（带/不带 LD_DEBUG）给出逐字节相同的 token 与相同的 cycles，且与 SimX 的 hidden/logits 逐位一致。

## 仍未证明的部分

1. **不可外推**：仅 q0 单条（1.45 s 级工作量）跑通，12 题规模、最坏题的内存/时间上界仍未测；q0 的 51.5 s 不能推 12 题总时长。
2. **墙钟不是性能证据**：51.5 s 中约 2.8 s 为 kernel 编译、其余为 RTL 仿真；它是"能跑完"的可用性数据，不是吞吐/延迟指标；跨机、跨缓存状态不可比（T1759 与 T1802 差 0.4 s 即来自编译缓存）。
3. **周期数的来源未被直接证明**：PERF 由运行时读设备计数器打印，我证明的是"进程装载并初始化了 librtlsim/libvortex-rtlsim 且无 simx"，而非"该计数器由 Verilator 模型递增"；要闭合需 rtlsim 侧计数器/波形或 VM_TRACE 级证据。
4. **仿真器资格**：Verilator 5.050 非课程锁定版本、无物理/协议映射认证（status.json 自述），因此本轮只能作"开发期 RTLSIM 定标"，不能作为正式评分口径。
5. **交付源码级零改动**：仅以六项冻结资产哈希 + T6 bindings 对齐证明（二进制层面），全树逐文件比对未穷尽（NOT_CHECKED）。
