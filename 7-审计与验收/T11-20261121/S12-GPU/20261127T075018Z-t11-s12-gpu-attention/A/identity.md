# A/identity.md · S11 四件 + 镜像 + RTLSIM（窗口内 maps）+ cucc + git 原文

> 采样时刻：2026-11-27T16:08:04+08:00（§3 表）与 16:10:35 / 16:11:14（运行窗口内 maps）、16:27:56（冻结前复核）。
> 全部为本包自己实测；原始输出：`A/identity-raw.txt`、`A/probe/maps-window-q02.txt`、`A/probe/maps-window-q06.txt`、`A/micro/maps-window.txt`。
> 采样脚本：`A/scripts/s12a_identity.sh`、`A/scripts/s12a_run.sh`（flock + 窗口内 /proc/<pid>/maps）、`A/scripts/s12a_freeze_files.sh`。

## 1. 运行窗口内实际加载的 RTLSIM（不是推测）

首条设备运行（probe_q02）启动后 **1 秒**（etimes=1）抓 `/proc/455/cmdline` 与 `/proc/455/maps`：

| 实际映射库（绝对路径） | maps 中段数 | 说明 |
|---|---|---|
| `/mnt/d/…/9-GPU复现/rtlsim-optimization/librtlsim.so` | 5 | RTLSIM 主体 |
| `/mnt/d/…/9-GPU复现/rtlsim-optimization/libvortex-rtlsim.so` | 3+ | Vortex RTLSIM 前端 |
| `/mnt/d/…/9-GPU复现/vortex/third_party/ramulator/libramulator.so` | 5 | 访存模型 |

argv 实测：`/mnt/d/RouteB-work/T11-S12-GPU-20261127T075018Z-t11-s12-gpu-attention/bin/probe_s12a_q02 /home/czz/t10/img/q02/image.bin`；
probe_q06 为同目录 `probe_s12a_q06` + `/home/czz/t10/img/q06/image.bin`（pid=548）。
需要写清的一点：可执行文件本身**不直接链接** rtlsim——rtlsim 是 ICD 装载后由 pocl 运行时 dlopen 的，
所以"ldd 看不到 rtlsim"是正常的，判据只能是运行窗口内的 /proc maps（本表即原文）。

## 2. sha256 / 字节 / mtime（同一采样时刻）

| # | 物 | sha256 | 字节 | mtime |
|---|---|---|---|---|
| 1 | 起点源码 cand_q02.cu（S11 PASS 候选） | e9af7a4eacc9bbf2af687d145903475e96648ba8d784c2d4f68b33a0e577c356 | 32,325 | 2026-11-26T17:35:08+08:00 |
| 2 | 起点源码 cand_q06.cu | 35de4ced3e9c31ca044e3033cd270187bba8feb3475e4c178a91b221a3299601 | 32,327 | 2026-11-26T17:35:08+08:00 |
| 3 | 镜像 /home/czz/t10/img/q02/image.bin | 916941cb2e26280e30be46a82e9769bdd68fa7a44d641171ee16af2da3b34fda | 1,066,432 | 2026-11-21T12:00:36+08:00 |
| 4 | 镜像 /home/czz/t10/img/q06/image.bin | 94d7434739bf16bc8c4e488804e5a92cc6a90a1bbf3dfcb2f57e79c2a7976d96 | 1,066,432 | 2026-11-21T12:00:36+08:00 |
| 5 | librtlsim.so | 81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c | 2,138,824 | 2026-11-19T14:14:15+08:00 |
| 6 | libvortex-rtlsim.so | 83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf | 107,528 | 2026-11-19T14:14:13+08:00 |
| 7 | cucc 工具链 | f88916ae993a6b34261f84e27f0ad2242b902031e84c4d4ae9f91c1324784542 | 12,147 | 2026-11-19T15:05:23+08:00 |

与 profile §5 prerequisites 冻结值**逐条一致**（第 1–7 项全部相同）。

## 3. S11 只读四件（S9 源与二进制）sha 与冻结值逐条一致

| 物 | 实测 sha256 | 冻结值出处 | 一致 |
|---|---|---|---|
| S9 源 port1_q02.cu | 549e7da10b547ebb078055fc53b3e07162b9483c4a4eb67a48900fa8c5cd0d1a（30,742 B） | S11 B/build.csv EXPSHA ctrl_q02 | 是 |
| S9 源 port1_q06.cu | 56c2dba2eb02b101bc24eb3d827d07765f9effabe73d206ca57200293d0f8f79（30,744 B） | S11 B/build.csv EXPSHA ctrl_q06 | 是 |
| S9 二进制 port1_q02 | 651040bc6583dc0f970d96070deab47734ff39a5fb9cddb19c7560d3b5d969b5（154,128 B） | S11 B/build.csv frozen_bin_sha256 ctrl_q02 | 是 |
| S9 二进制 port1_q06 | 086b9b5235d4723f7a412bf6ad3c31ad6b144b9c5241dc1e4af1e4928daab290（154,128 B） | S11 B/build.csv frozen_bin_sha256 ctrl_q06 | 是 |

本轮**没有改动** S9/S10/S11 任何文件（只读拷贝进 experiment/src/s11，只读 sha 采样）。

## 4. 版本 / 构建串

- RTLSIM 两件：S11 已查证**无版本串**（readelf -d 无 SONAME、.comment 只有 GCC 13.3.0、strings 只有 VX_* 符号名与 build-id）。
  本包沿用该结论并只按 sha256 认定身份——本轮未重复执行 readelf/strings（避免与 S11 结论重复劳动），
  本条是对 S11 结论的引用，不是本包实测；本包实测项是 §1 的 maps 与 §2 的 sha。
- cucc：`cucc --version` 在无 `HIP_CLANG_PATH` 时输出
  `warning: cucc is a work-in-progress…` + `Hip Clang Compiler not found` + `sh: 1: /home/blaisetine/vortex_ci_tools/llvm-vortex/bin/clang++: not found`
  （即**无可用版本串**，仅符号/告警文本）；构建必须 `export HIP_CLANG_PATH=$ROOT/shim/llvm/bin`（S11 s11b_build.sh L18 的同一做法）。

## 5. workroot 不是 git 仓库（E1 替代口径 ①）

```
$ cd /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付 && git rev-parse --is-inside-work-tree
fatal: not a git repository (or any parent up to mount point /mnt)
Stopping at filesystem boundary (GIT_DISCOVERY_ACROSS_FILESYSTEM not set).
```

替代口径 ②（每件被绑定文件 SHA256 + mtime）见 §2、§3；③（S11 只读 4 件 sha 逐条一致）见 §3。三项齐全。

## 6. 本轮产物 sha（同一采样时刻）

| 物 | sha256 | 字节 |
|---|---|---|
| A/candidate/src/cand_q02_s12.cu | 2ee4f6dba4408efdedcc1ec825e1cb9b501c4e00b99bf21184e0300c6b56a102 | 32,377 |
| A/candidate/src/cand_q06_s12.cu | 64b3877edfea25330a88de7265d07ec3a8e9c8efdd35e1fbd98d9d4ef1e2c992 | 32,379 |
| bin/cand_q02_s12（只编译未跑整题） | d4336ea45d726793d2e57531d49a90d19a9c4c7e2be9137904a93f03d0216c1e | 154,128 |
| bin/cand_q06_s12（只编译未跑整题） | 024ba3f769c1fad68777a5a60d791b7c4f984f3d8767e4d5ada5db047a885cf2 | 154,128 |
| bin/probe_s12a_q02 | 41851b796f16be70771980c203898aecdc4b54a2124722c4d4e8517ea1888de5 | 154,128 |
| bin/probe_s12a_q06 | b58722027ecbaa229fe15ddec252c3460f9426ec11537f0e823383e01895aff7 | 154,128 |
| bin/micro_s12a | 0903c4df41312d6d7a052a511e7cbf97f703a79674e028c9cc24672809000e64 | 80,024 |
| A/micro/micro_s12a.cu | 25b32dcf6b5e5e162fe1da777cbc8b17fa147fe3548128bcceec3aeb1c581020 | 25,958 |

已知坑（沿用 S11 记录）：未改源码重建的二进制与冻结件不逐字节等同，控制臂只按行为+cycles 等价，不判哈希。本轮候选/探针/小内核都是新构建，不做哈希等同声称。
