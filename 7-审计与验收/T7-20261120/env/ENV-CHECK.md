# T7 · 环境核对（任务 1）

- 日期：2026-11-20 17:43–18:05 (+08:00)
- 运行身份：WSL2 发行版 **Ubuntu-24.04**（Ubuntu 24.04.5 LTS, noble），内核 6.18.58.1-microsoft-standard-WSL2，x86_64，用户 czz
- 目的：在**不改交付、不装系统包**的前提下，把 T6 卡住的 `libOpenCL.so.1` 补齐到可解析，并固定本轮实际加载路径与 SHA
- 结论：**依赖已解析（RESOLVED）**；未用到 `sudo apt-get install`，系统 dpkg/ldconfig 仍是「无 OpenCL」

---

## 1. 冻结资产复核（与 T6 逐项一致）

| 资产 | 期望 SHA256（T6 P0-status.json） | 本轮实测 | 结论 |
|---|---|---|---|
| native_nano（q0 可执行） | d1fa240e…f4090b | d1fa240e466d31f5475b086107d0ce9e96ee57582217a92075babeb962f4090b | 一致 |
| image.bin（q0 镜像） | 8f27d85e…8606c0 | 8f27d85e2e1c9abd62415c42e7e65bdac3d34589de6c91a33a3e7240dd8606c0 | 一致 |
| librtlsim.so | 81028deb…dc0e8c | 81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c | 一致 |
| libvortex-rtlsim.so | 83114d4c…3a11cf | 83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf | 一致 |
| libpocl.so.2.14.0 | c9cbeaf7…ea59814 | c9cbeaf7c92ab72757315d94d70f3217fc471439ff856e3b664167c6eea59814 | 一致 |
| libCHIP.so | 本轮首次登记 | 1ecdc073315c5f41f995828efd97c0c8150b7b990329cf228e60c56ef8c53ddd（35,588,008 B） | 基准 |
| 交付自带 pocl.icd | dcf1af22…7f4300d9（陈旧路径） | dcf1af2225ad0f796ac7d86aa60c4d8787f0d6e1965f3c09f0accb1b7f4300d9 | **未改动**，仍指向 /mnt/c/Users/Camellia |

Vortex 配置沿用 T6 已核实结论：CORES=1 / WARPS=2 / THREADS=4 / FPU=STD / TCU=TFR / `-DNDEBUG -DPERF_ENABLE` / VM_TRACE=0；本轮未重编任何仿真器或二进制，故配置继承成立（证据：P0-env.txt 与 build 目录），vendor 资产 SHA 相同即是同一构建。

---

## 2. libOpenCL.so.1：从缺失到可解析

### 2.1 缺失现状（与 T6 相同）

```
$ ldconfig -p | grep -i opencl      -> (无输出)
$ dpkg -l | grep -iE 'ocl-icd|opencl' -> (无输出)
$ find / -xdev -name 'libOpenCL.so*'  -> (无结果)
```

`libCHIP.so` 的 NEEDED 含 `libOpenCL.so.1`；`native_nano` 的 RUNPATH 仍指向已消失的 `/mnt/c/Users/Camellia/…`。

### 2.2 取得（Ubuntu 官方源，只下载不安装）

```
$ apt-cache policy ocl-icd-libopencl1
  Candidate: 2.3.2-1build1   (noble/universe, noble-updates/main amd64)
$ apt-get download ocl-icd-libopencl1
  Get:1 http://archive.ubuntu.com/ubuntu noble/universe amd64 ocl-icd-libopencl1 amd64 2.3.2-1build1 [38.5 kB]
```

包与索引对账（**SHA 由 apt 校验 + 我方复核双证**）：

| 项 | 值 |
|---|---|
| 文件 | `ocl-icd-libopencl1_2.3.2-1build1_amd64.deb`（38,530 B） |
| 实测 SHA256 | `6d98029b06335bc23166834719ac5e697bcb4a136b40eebc263dfe481e05839b` |
| apt 索引 SHA256 | `6d98029b06335bc23166834719ac5e697bcb4a136b40eebc263dfe481e05839b`（noble-updates/main 与 noble/universe 两处一致） |
| 架构/发行版 | amd64 / noble，Depends: libc6 (>= 2.34) |
| 索引原文 | `env/apt-Packages-entry.txt` |

解包到**独立实验目录**（不进系统）：

```
dpkg-deb -x ocl-icd-libopencl1_2.3.2-1build1_amd64.deb ~/t7-q0/deps/ocl-icd
  -> ~/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu/libOpenCL.so.1 -> libOpenCL.so.1.0.0
```

| 项 | 值 |
|---|---|
| 实际加载路径 | `/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu/libOpenCL.so.1` → realpath `…/libOpenCL.so.1.0.0` |
| 文件 SHA256 | `4f604bad7420b753bad559186002c58064d5c97813b107ea11c249fb1820b33a` |
| 大小 | 见 `env/` 内副本；ELF 64-bit x86-64，BuildID d2452d21c3… |

复核「确实没装进系统」：

```
$ dpkg -l | grep -iE 'ocl-icd|opencl' -> (无输出，仍未安装)
$ ldconfig -p | grep -i opencl        -> (无输出)
```

### 2.3 本轮专用 pocl.icd

交付自带的 `tools/pocl/etc/OpenCL/vendors/pocl.icd` 指向已消失的 Camellia 根（T6 已记为 B2），本轮**不改交付**，改为新建本轮专用 vendor 目录：

```
~/t7-q0/icd/pocl.icd  (114 B)
/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/pocl/lib/libpocl.so.2.14.0
```

| 项 | 值 |
|---|---|
| 路径 | `/home/czz/t7-q0/icd/pocl.icd`（副本 `env/pocl.icd.t7`） |
| SHA256 | `60bcb8cd8ad25ae72ed402d59b337d9f8fc73a89e3e0c14761bcd7b7e5aec02b` |
| 指向的 libpocl | `…/9-GPU复现/tools/pocl/lib/libpocl.so.2.14.0`（真实路径，非 symlink） |
| 生效方式 | `OCL_ICD_VENDORS=/home/czz/t7-q0/icd` |
| 交付原件 | 仍是 `dcf1af22…`，本轮零改动 |

### 2.4 解析验证

```
$ ldd native_nano | grep -i opencl
  libOpenCL.so.1 => /home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu/libOpenCL.so.1
$ ldd libCHIP.so | grep -i opencl        -> 同上（无 not found）
```

ICD 握手（`env/opencl-platform-probe.txt`）：

```
loader= /home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu/libOpenCL.so.1.0.0
clGetPlatformIDs rc=0 num_platforms=1
```

> 注意：该探针只有在**完整运行环境**（含 `vortex-build/sw/runtime`、`rtlsim-optimization`、`ramulator`、`pocl/lib`、`llvm-vortex/lib`）下才返回 1 个平台；只给 ocl-icd + pocl 时会返回 `rc=-1001 / 0 平台`（pocl 的 vortex 驱动需要 libvortex 才能枚举设备）。这一点已在本轮实测中遇到并排除。

---

## 3. 库链预检：除 libOpenCL 外还有两处打包缺口（本轮已绕过，未改交付）

T6 只走到「缺 libOpenCL」；本轮补上后发现 **pocl-vortex 的 kernel 编译链另有两条硬编码路径**，两者都是**打包时缺文件/缺别名**，不是本机环境问题：

| 缺口 | 现象 | 证据 | 本轮处理 |
|---|---|---|---|
| ① 工具链没有 `clang` 这个名字 | `env: '…/llvm-vortex/bin/clang': No such file or directory` | `runs/q0-20261120T1749/run.log` | `llvm-vortex/bin` 里只有 `clang-20`；pocl 按 `$LLVM_PREFIX/bin/clang` 调用 |
| ② 没有 `ld.lld` | `clang: error: invalid linker name in argument '-fuse-ld=lld'` | `runs/q0-20261120T1754/run.log` | `llvm-vortex/bin` 只有通用 `lld`（按 argv[0] 分派），没有 `ld.lld` 别名 |

绕过办法（**全部在交付之外**，只建 shim 目录）：

```
~/t7-q0/shim/llvm/bin/{* -> 交付 llvm-vortex/bin/*, clang -> clang-20, ld.lld -> lld}
~/t7-q0/shim/llvm/{lib,include,share,libexec -> 交付对应目录}
导出 LLVM_PREFIX=~/t7-q0/shim/llvm，并把 $LLVM_PREFIX/bin 加到 PATH
```

因此 `LLVM_PREFIX` 是本轮**唯一偏离 T6 env 回放的变量**（另一处是 `OCL_ICD_VENDORS` 与 `LD_LIBRARY_PATH` 前置 ocl-icd 目录）。

---

## 4. 本轮 env 来源与改动（全部可复算）

- 来源：`7-审计与验收/T6-20261120/P0-make-n-run-rtlsim.txt` 第 7 行（`make -n run-rtlsim` 的 K=V 回放），原样保留 `POCL_VORTEX_CFLAGS / POCL_VORTEX_LDFLAGS / POCL_VORTEX_BINTOOL / POCL_PATH_LLVM_SPIRV / POCL_IGNORE_CL_STD / POCL_VORTEX_XLEN`
- 三处显式改动（其余逐字相同）：
  1. `OCL_ICD_VENDORS` → `/home/czz/t7-q0/icd`（本轮 icd）
  2. `LD_LIBRARY_PATH` 前置 `~/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu`，并保留 `rtlsim-optimization`、`ramulator`、`chipstar/lib`、`pocl/lib`、`vortex-build/sw/runtime`、`llvm-vortex/lib`
  3. `LLVM_PREFIX` → shim 目录（见 §3）
- 运行脚本固化在 `env/run-q0.sh`、`run-q0-v2.sh`、`run-q0-v3.sh`、`run-q0-v4.sh`（v4 = 验收运行，多一个 `LD_DEBUG=libs`）

---

## 5. 一句话

依赖这条**已通**：`libOpenCL.so.1` 由官方 ocl-icd 包解出并可解析，pocl 通过本轮 icd 枚举出 1 个 `Vortex OpenGPU` 平台，kernel 可在 3.5 s 内编出并在 RTLSIM 上执行；两处工具链别名缺口用交付外的 shim 补齐，交付本身零改动。
