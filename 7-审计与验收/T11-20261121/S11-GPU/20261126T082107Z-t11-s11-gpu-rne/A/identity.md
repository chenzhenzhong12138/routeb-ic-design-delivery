# A/identity.md · S9 冻结 port1 身份绑定（采样 2026-11-26T16:45:39+08:00）

全部命令在 WSL `Ubuntu-24.04` 下执行；原始输出见 `logs/env.txt`（本轮实验区 `D:\RouteB-work\T11-S11-GPU-20261126T082107Z-t11-s11-gpu-rne\logs\env.txt`）。

## 1. 源码 / 二进制 / 镜像 sha256（逐项与任务书表比对）

| 项 | 期望 | 实测 | 结论 |
|---|---|---|---|
| src/port1_q02.cu | 549e7da1…d0d1a | 549E7DA10B547EBB078055FC53B3E07162B9483C4A4EB67A48900FA8C5CD0D1A | 一致 |
| src/port1_q06.cu | 56c2dba2…0f8f79 | 56C2DBA2EB02B101BC24EB3D827D07765F9EFFABE73D206CA57200293D0F8F79 | 一致 |
| bin/port1_q02 | 651040bc…d969b5（154128 B） | 651040BC6583DC0F970D96070DEAB47734FF39A5FB9CDDB19C7560D3B5D969B5，154128 B | 一致 |
| bin/port1_q06 | 086b9b52…aab290（154128 B） | 086B9B5235D4723F7A412BF6AD3C31AD6B144B9C5241DC1E4AF1E4928DAAB290，154128 B | 一致 |
| image q02 | 916941cb…3b34fda | 916941cb2e26280e30be46a82e9769bdd68fa7a44d641171ee16af2da3b34fda（1066432 B） | 一致 |
| image q06 | 94d74347…7976d96 | 94d7434739bf16bc8c4e488804e5a92cc6a90a1bbf3dfcb2f57e79c2a7976d96（1066432 B） | 一致 |

镜像绝对路径**取自 S9 真实命令行**，不是猜的：`gpu/runs/port1_q02/launch.txt` 第 2 行 `img=/home/czz/t10/img/q02/image.bin`；q06 同构 `/home/czz/t10/img/q06/image.bin`。
（`/home/czz/t10/img/*` 在 WSL 内，不在 Windows 交付树里。）

## 2. 逐字编译参数

取自 `gpu/scripts/gpubuild-s9b.sh` L18 的 CUCC 变量（本轮只替换源码名/输出名）：

```
/home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/bin/cucc -O2 -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs -std=c++17 -DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4 -DVX_CFG_FPU_TYPE=STD --offload-pointer-width=32 --hip-path=<ROOT>/tools/chipstar -L<ROOT>/tools/chipstar/lib -Wl,-rpath,<ROOT>/tools/chipstar/lib -Wl,-rpath-link,<LIVE>/…/vortex-build/sw/runtime -Wl,-rpath-link,<ROOT>/tools/pocl/lib -Wl,-rpath-link,<ROOT>/tools/llvm-vortex/lib -O2 -I. <SRC>.cu -o <BIN> -L/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu -l:libOpenCL.so.1 -lpthread
```

本轮实测复现：`s11a_port1_q02` 154128 B / `32daca9c851009cb87db78bad4159871c85a9c5e7491e44608402ec0beec47f8`、`s11a_port1_q06` 154128 B / `97d04e306bfce9da1a33e6107d85e35d25982329dd3e42f587e91e0af1c85345`。
体积与冻结件同为 154128 B（源码只多一个 22 行 helper + 1 行调用替换），哈希不同是预期。

## 3. 实际加载的 RTLSIM（E1 第三项）

`ldd bin/port1_q02` 的相关行（原始输出见 env.txt）：

```
libOpenCL.so.1 => /lib/x86_64-linux-gnu/libOpenCL.so.1
libCHIP.so => /home/czz/t11s9gpu-20261125T195013Z/tools/chipstar/lib/libCHIP.so
```

可执行件不直接链 rtlsim：rtlsim 由 ICD 在运行期经 `VORTEX_DRIVER=rtlsim` + `LD_LIBRARY_PATH` 里的 `9-GPU复现/rtlsim-optimization` 加载。该目录实物与 sha256：

| 文件 | 字节 | sha256 |
|---|---|---|
| `9-GPU复现/rtlsim-optimization/librtlsim.so` | 2138824 | `81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c` |
| `9-GPU复现/rtlsim-optimization/libvortex-rtlsim.so` | 107528 | `83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf` |

版本/构建串：`librtlsim.so` 内可见符号 `VX_allocator / VX_cache_bank / VX_cache_mshr / VX_csr_data / VX_csr_unit / VX_cta_dispatch / VX_fcvt_unit / VX_fetch`；`libvortex-rtlsim.so` 内可见 `rtlsim.so`、`vx_dev_init` 及其 mangled 重载。**没有**语义化版本号字符串（如实记录：该构建未打版本串）。

## 4. workroot git（E1 第四项）

```
$ git -C "<workroot>" rev-parse HEAD
fatal: not a git repository (or any parent up to mount point /mnt)
rc=128
$ git -C "<workroot>" status --porcelain
fatal: not a git repository …（同上）
```

**结论：交付根不是一个 git 仓库**，本轮无法提供 HEAD/porcelain。这不是本轮造成的（本轮只在三个 write_root 内新建文件）。E1 第四项只能以「命令 + 原始失败输出 + 该事实」入账，按 profile §6.2 E1 的判法由 tester 裁决。

## 5. 单实例（E6）

`2026-11-26T16:45:39+08:00` 采样：`ps -eo pid,etimes,args | grep -Ei 'rtlsim|vortex|native_nano|port1_q|port_q|attr[0-9]|micro'` → `NONE (no matching process)`。
本轮所有设备运行前/后快照见 `A/micro/ps.txt`（首尾相接，含时间戳）。


## 6. 被绑定物的 SHA256 + 字节数 + mtime（R2 补录）

采样命令（Windows 侧，PowerShell，只读）：
```
(Get-Item <path>).LastWriteTime  →  转 ISO8601 带 +08:00
Get-FileHash <path> -Algorithm SHA256
(Get-Item <path>).Length
```
采样时刻：**2026-11-26T17:09+08:00**。
WSL 侧镜像用：
```
sha256sum /home/czz/t10/img/q0{2,6}/image.bin
stat -c %s <file>
TZ=Asia/Shanghai date -r <file> +%Y-%m-%dT%H:%M:%S+08:00
```
同一采样时刻的原始输出：实验区 `logs/imgstat.txt`（`SAMPLE_NOW=2026-11-26T17:08:33+08:00`）。

| 被绑定物 | SHA256 | 字节 | mtime |
|---|---|---:|---|
| S9 src/port1_q02.cu | `549e7da10b547ebb078055fc53b3e07162b9483c4a4eb67a48900fa8c5cd0d1a` | 30742 | 2026-11-26T04:50:57+08:00 |
| S9 src/port1_q06.cu | `56c2dba2eb02b101bc24eb3d827d07765f9effabe73d206ca57200293d0f8f79` | 30744 | 2026-11-26T04:50:57+08:00 |
| S9 bin/port1_q02 | `651040bc6583dc0f970d96070deab47734ff39a5fb9cddb19c7560d3b5d969b5` | 154128 | 2026-11-26T04:51:24+08:00 |
| S9 bin/port1_q06 | `086b9b5235d4723f7a412bf6ad3c31ad6b144b9c5241dc1e4af1e4928daab290` | 154128 | 2026-11-26T04:51:37+08:00 |
| image q02 | `﻿916941cb2e26280e30be46a82e9769bdd68fa7a44d641171ee16af2da3b34fda` | 1066432 | 2026-11-21T12:00:36+08:00 |
| image q06 | `94d7434739bf16bc8c4e488804e5a92cc6a90a1bbf3dfcb2f57e79c2a7976d96` | 1066432 | 2026-11-21T12:00:36+08:00 |
| RTLSIM librtlsim.so | `81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c` | 2138824 | 2026-11-19T14:14:15+08:00 |
| RTLSIM libvortex-rtlsim.so | `83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf` | 107528 | 2026-11-19T14:14:13+08:00 |
| 候选 src port1_q02.cu（run 根） | `e9af7a4eacc9bbf2af687d145903475e96648ba8d784c2d4f68b33a0e577c356` | 32325 | 2026-11-26T16:33:11+08:00 |
| 候选 src port1_q06.cu（run 根） | `35de4ced3e9c31ca044e3033cd270187bba8feb3475e4c178a91b221a3299601` | 32327 | 2026-11-26T16:33:11+08:00 |
| 候选二进制 s11a_port1_q02 | `32daca9c851009cb87db78bad4159871c85a9c5e7491e44608402ec0beec47f8` | 154128 | 2026-11-26T16:40:03+08:00 |
| 候选二进制 s11a_port1_q06 | `97d04e306bfce9da1a33e6107d85e35d25982329dd3e42f587e91e0af1c85345` | 154128 | 2026-11-26T16:40:07+08:00 |
| 小内核二进制 micro_s11a | `30bc0062f0b539a920bb1c1e6f6807936ff53bceeba68656946c4de300d78fa7` | 46624 | 2026-11-26T16:39:59+08:00 |

说明：
- 上表 12 件覆盖任务要求的六类（S9 源码 2、S9 二进制 2、两题镜像 2、RTLSIM/.so 2、候选 src 2、候选二进制 2），另附小内核二进制 1 件。
- **只重新读取元数据，未修改任何被绑定文件**；mtime 与 Round 0 采样时一致（S9 件与镜像的 mtime 都早于本 run 起始的 2026-11-26T08:21Z）。
- 候选 src 的 mtime 是 Round 0 生成时刻，本轮修复**没有触碰**候选源码（sha 不变，见 `A/refreeze-check.txt`）。
