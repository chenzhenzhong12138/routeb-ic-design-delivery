# T6 · P0 定标报告 —— GPU Nano q0（baseline，单条 RTLSIM）

- 日期：2026-11-20
- 角色：实现员（只做 P0 定标，不改交付源码、不碰优化变体）
- **结论：失败（FAILED）** —— 卡在**进程启动之前**，属于**缺系统库**，不是镜像格式、不是驱动参数、不是超时。
- 仿真**从未开始**，因此**没有 cycles、没有 tokens、没有仿真耗时**。已用 1 次尝试（上限 2 次），未盲目重试。

---

## 1. 一句话根因

冻结可执行 `native_nano` 依赖 `libCHIP.so`，而 `libCHIP.so` 的 `DT_NEEDED` 里有 **`libOpenCL.so.1`（ocl-icd ICD loader）**。
本机 WSL Ubuntu-24.04 **整机没有这个库**，于是加载器直接报错退出：

```
/…/00/kernel-source-and-binary/native_nano: error while loading shared libraries:
libOpenCL.so.1: cannot open shared object file: No such file or directory
exit=127
```

**这个库不是 pocl**。`libpocl.so.2.14.0` 只导出 8 个 `POcl*` 厂商符号，**没有** `clGetPlatformIDs`，所以不能拿它冒充 loader（已验证，见 §4）。

---

## 2. 已完成的、可复用的工作（不是白跑）

| 项 | 结果 |
|---|---|
| 资产与哈希 | `librtlsim.so` = `81028deb…`（与计划一致）；`libvortex-rtlsim.so` = `83114d4c…`；`native_nano` = `d1fa240e…`（= status.json 里 q0 的原物，且与 `dcc892…` 工作目录副本**逐字节相同**）；`image.bin` = `8f27d85e…` |
| 环境获取法 | 按计划 §3.3「做法 A」用 `make -n run-rtlsim` 取到完整 K=V 行，**没有执行 `make run-rtlsim`**。为避免 `$(MAKE)` 递归在 `-n` 下仍被执行而触发重建，额外用 `MAKE=/bin/true` 中和（`VORTEX_BUILD` 在 Makefile 里是 `:=`，必须用命令行覆盖）。完整打印结果存为 `P0-make-n-run-rtlsim.txt`。 |
| 旧路径回填 | `/mnt/c/Users/Camellia/…` → `/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/…`，已全量替换（该旧根目录**已不存在**） |
| 库链预检 | `librtlsim.so` → `libramulator.so`（ramulator 目录，已就位）；`libvortex-rtlsim.so` → `librtlsim.so`（RT 目录，已就位）；`libpocl` 的 29 个 LLVM 依赖在 `llvm-vortex/lib` 下全部可解 |
| CONFIGS 一致性 | `rtlsim_config.stamp`：CORES=1 / WARPS=2 / THREADS=4 / FPU=STD / TCU=TFR / `-DNDEBUG -DPERF_ENABLE` / VM_TRACE=0 —— 与 nano 完全一致 |
| ICD 旧路径 | 已用 `/tmp/t6-q0/icd/pocl.icd` 覆盖（见 §5 B2），**未改动交付目录任何文件** |

> 也就是说：**env 回放链路已经打通到「只差一个系统库」**，一旦 B1 关闭即可直接重跑，不需要再摸索。

---

## 3. 判据核对

| 判据 | 结果 |
|---|---|
| 进程退出码 | **127**（动态链接器失败，非仿真失败） |
| 日志里 PERF cycles/instrs | **无**（未产生 `PERF:` 行） |
| 输出 tokens 是否 23,52,109,4 | **无输出**，无从比对；SimX 同二进制基准为 `step=0..3 token=23,52,109,4` + `PERF: instrs=672329, cycles=6688203, IPC=0.101`（`00/execute.log:94-101`） |
| 实际耗时 | **< 1 s**（`timeout 2700` 封装，未触发；`timed_out=false`） |
| librtlsim sha | `81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c` ✅ |
| VORTEX 配置行 | 见上表，✅ 与 nano 一致 |

**归因（四选一）**：缺库 ✅ ｜ 镜像格式 ✗ ｜ 驱动参数 ✗ ｜ 超时 ✗

---

## 4. 缺库证据链（可直接复核）

```
$ readelf -d tools/chipstar/lib/libCHIP.so | grep NEEDED
 (NEEDED) Shared library: [libOpenCL.so.1]          # 唯一的缺口
 (RUNPATH) Library runpath: [/usr/lib/x86_64-linux-gnu]

$ nm -D --defined-only tools/pocl/lib/libpocl.so.2.14.0 | grep -wE "clGetPlatformIDs|clCreateContext"
 (无输出)                                            # pocl 是 ICD 厂商实现，不是 loader
$ nm -D --undefined-only tools/chipstar/lib/libCHIP.so | grep clGetPlatformIDs
 U clGetPlatformIDs@OPENCL_1.0                       # 版本化符号，必须是真 loader

$ dpkg -l | grep -iE 'ocl-icd|opencl'     -> (none)
$ find / -xdev -name 'libOpenCL.so*'      -> (无结果)
$ ldconfig -p | grep -i opencl            -> (无结果)
$ apt-cache policy ocl-icd-libopencl1
  Installed: (none)   Candidate: 2.3.2-1build1   (noble-updates/main)
```

**为什么没有自行安装**：任务边界写明「不安装 apt 包」。而且**也装不上**——WSL 出网是坏的：

```
$ curl https://archive.ubuntu.com/ubuntu/        -> (35) OpenSSL SSL_connect: SSL_ERROR_SYSCALL
$ curl http://archive.ubuntu.com/…/Release       -> http=502
/etc/resolv.conf -> nameserver 10.255.255.254
wsl 启动即告警：检测到 localhost 代理配置，但未镜像到 WSL
```

---

## 5. 两个卡点

### B1（硬卡点，需主 agent 决策）
**`libOpenCL.so.1` 缺失。** 修法一条：
```bash
sudo apt-get install -y ocl-icd-libopencl1     # 38,530 B
```
前置条件：先把 WSL 的出网修好（镜像 Windows 代理，或换国内源），否则 apt 拿不到包。
> 备选（不需 root、不算「装包」但需你点头）：把 .deb 下到 /tmp 后 `dpkg -x` 解出 `libOpenCL.so.1`，仅通过 `LD_LIBRARY_PATH` 注入，不动系统。是否允许，请主 agent 明示。

### B2（已就地绕过，无需决策）
交付里的 `tools/pocl/etc/OpenCL/vendors/pocl.icd` **仍然指向已消失的 `/mnt/c/Users/Camellia/…`**（116 B，单行）。
它的 sha256 `dcf1af22…` 正好等于 `environment-check.json` 里 `relocations[0].after` —— 说明那次「重定位」**实际没有改写这个文件**，是个**静默失效的迁移项**，值得回填到交付物里（会影响所有走 chipStar 的 GPU 运行，不止 T6）。
本次已用 `OCL_ICD_VENDORS=/tmp/t6-q0/icd` 绕过，未改动交付文件。

---

## 6. 下一步建议

1. **（唯一阻塞项）** 关掉 B1：装 `ocl-icd-libopencl1`。这一步约 1 分钟，装完 P0 就可以真正开跑。
2. 装完立刻重跑，命令已固化在 `/tmp/t6-q0`（脚本见 §7）。届时只需看三件事：`exit=0`、`token=23,52,109,4`、`PERF: cycles=`，即可拿到「2.3 min/条 还是 24 min/条」的定标结论，决定 12 题规模。
3. **不要**因为这次失败就去 `make run-rtlsim` 或重跑 Verilator：仿真器与二进制均已验证完好，问题纯在宿主缺包。
4. 顺带把 B2 的 `pocl.icd` 回填进交付（或写进`normalize_checkout.py`），否则换机复现还会再踩一次。

---

## 7. 关掉 B1 后的重跑命令（已就绪）

```bash
R="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
BUILD="$R/student-mini-v1-cpu-gpu/sources/build/student-mini/native-gpu/a6e2b2f44258a0a7f694d57f18f00ea059d99b7767d103b29dbe9f2b4c5dac17/vortex-build"
RT="$R/9-GPU复现/rtlsim-optimization"; TOOLS="$R/9-GPU复现/tools"
RAM="$R/9-GPU复现/vortex/third_party/ramulator"
IMG="$R/8-本轮实验/Nano冻结问题GPU目标-20261108/00/image/image.bin"
BIN="$R/8-本轮实验/Nano冻结问题GPU目标-20261108/00/kernel-source-and-binary/native_nano"

# env = make -n run-rtlsim 回放（见 P0-make-n-run-rtlsim.txt 最后一行，去掉 ./native_nano 后 eval export）
export LD_LIBRARY_PATH="$RT:$RAM:$BUILD/sw/runtime:$TOOLS/chipstar/lib:$TOOLS/pocl/lib:$TOOLS/llvm-vortex/lib:/usr/lib/x86_64-linux-gnu"
export VORTEX_DRIVER=rtlsim VORTEX_PROFILING=0 VORTEX_CP_POLL_TIMEOUT_S=1800
# 若 pocl.icd 未回填，保留这行；回填后即可删掉
export OCL_ICD_VENDORS=/tmp/t6-q0/icd

mkdir -p /tmp/t6-q0/out && cd /tmp/t6-q0/out
time timeout 2700 "$BIN" "$IMG" > run.log 2>&1; echo "exit=$?" | tee -a run.log
grep -E '^(STUDENT_NATIVE_GPU|PERF:)' run.log
```

---

## 8. 证据清单（本目录）

| 文件 | 内容 |
|---|---|
| `P0-attempt1-run.log` | 第 1 次（也是唯一一次）运行的**完整 stdout+stderr 原文**，含 `exit=127` |
| `P0-ldd.txt` | `native_nano` / `librtlsim.so` / `libvortex-rtlsim.so` / `libCHIP.so` / `libpocl` 的 ldd 与 NEEDED 全量 |
| `P0-env.txt` | 全部资产 sha256、`rtlsim_config.stamp` 关键行、生效的 env 覆盖、两个卡点的原文证据 |
| `P0-make-n-run-rtlsim.txt` | `make -n run-rtlsim` 的完整打印（env 回放来源，可直接复用） |
| `P0-status.json` | 机器可读状态（`status=FAILED`、`failure_class=missing_system_library`、`promotable=false`） |
| `P0-REPORT.md` | 本文件 |
