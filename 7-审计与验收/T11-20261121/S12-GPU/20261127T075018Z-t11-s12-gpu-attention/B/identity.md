# B/identity.md · B 包来源绑定（本轮重采，不复用 A 采样时刻）

采样时刻：2026-11-27T17:10:21+08:00（首采，raw/identity-raw-pre-run.txt）与 2026-11-27T17:24+08:00（补齐候选副本后重采，raw/identity-raw.txt）；版本串补充 17:26（raw/identity-version.txt）。四次设备运行窗口内的 /proc maps 见 B/runs/<arm>/maps-window.txt。

## ① 实际加载的 RTLSIM（路径 + SHA256 + 大小/mtime）

| 库 | 路径 | sha256 | 字节 | mtime |
|---|---|---|---|---|
| librtlsim.so | `.../9-GPU复现/rtlsim-optimization/librtlsim.so` | 81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c | 2,138,824 | 2026-11-19 14:14:15 |
| libvortex-rtlsim.so | `.../9-GPU复现/rtlsim-optimization/libvortex-rtlsim.so` | 83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf | 107,528 | 2026-11-19 14:14:13 |

与 profile §5 冻结值逐条 **MATCH**。加载路径不是推测：8 次运行窗口内 /proc/<pid>/maps 都命中上述 librtlsim.so（B/runs/*/maps-window.txt）。

## ② 版本 / 构建串

- librtlsim.so / libvortex-rtlsim.so：**无构建版本串，仅符号名**。查过的命令：`strings librtlsim.so | grep -iE "version|rtlsim v|built|git"`、`strings libvortex-rtlsim.so | grep -iE "version|built|git"`（命中项全是 fmt/std 的 C++ mangled 符号，无版本串）。
- 工具链 cucc：`cucc --version` → `clang version 20.1.8 (https://github.com/vortexgpgpu/llvm.git 4c836512a60c0b965bb298104e084cd0f07ca962)`；cucc 本体 sha256 = f88916ae993a6b34261f84e27f0ad2242b902031e84c4d4ae9f91c1324784542（与 profile 一致）。
  注意：不带 HIP_CLANG_PATH 时 cucc 直接报 `Hip Clang Compiler not found`；构建脚本按 A 的 env 块设置了它。

## ③ 每件被绑定文件（12 件：源码 4 / 二进制 4 / 镜像 2 / rtlsim 2）

| # | 文件 | sha256 | 字节 | mtime |
|---|---|---|---|---|
| 1 | S11 B/src/cand_q02.cu（控制源码原样） | e9af7a4eacc9bbf2af687d145903475e96648ba8d784c2d4f68b33a0e577c356 | 32,325 | 2026-11-26 17:35:08 |
| 2 | S11 B/src/cand_q06.cu（控制源码原样） | 35de4ced3e9c31ca044e3033cd270187bba8feb3475e4c178a91b221a3299601 | 32,327 | 2026-11-26 17:35:08 |
| 3 | A/candidate/src/cand_q02_s12.cu | 2ee4f6dba4408efdedcc1ec825e1cb9b501c4e00b99bf21184e0300c6b56a102 | 32,377 | 2026-11-27 16:27:57 |
| 4 | A/candidate/src/cand_q06_s12.cu | 64b3877edfea25330a88de7265d07ec3a8e9c8efdd35e1fbd98d9d4ef1e2c992 | 32,379 | 2026-11-27 16:27:57 |
| 5 | bin/b/ctrl_s12_q02（B 重建） | 6ce0a79c12a7abaed7187a8f7d84b411446481fab2320a19e3958af3fccaf3e0 | 154,128 | 2026-11-27 17:10:17 |
| 6 | bin/b/ctrl_s12_q06（B 重建） | 98645b03a63ff1ef719c0b5150de001e78177e825da3f74872f4367625b1aa47 | 154,128 | 2026-11-27 17:10:20 |
| 7 | bin/b/cand_s12_q02（A 冻结件副本） | d4336ea45d726793d2e57531d49a90d19a9c4c7e2be9137904a93f03d0216c1e | 154,128 | 2026-11-27 16:21:39 |
| 8 | bin/b/cand_s12_q06（A 冻结件副本） | 024ba3f769c1fad68777a5a60d791b7c4f984f3d8767e4d5ada5db047a885cf2 | 154,128 | 2026-11-27 16:21:39 |
| 9 | /home/czz/t10/img/q02/image.bin | 916941cb2e26280e30be46a82e9769bdd68fa7a44d641171ee16af2da3b34fda | 1,066,432 | 2026-11-21 12:00:36 |
| 10 | /home/czz/t10/img/q06/image.bin | 94d7434739bf16bc8c4e488804e5a92cc6a90a1bbf3dfcb2f57e79c2a7976d96 | 1,066,432 | 2026-11-21 12:00:36 |
| 11 | librtlsim.so | 81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c | 2,138,824 | 2026-11-19 14:14:15 |
| 12 | libvortex-rtlsim.so | 83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf | 107,528 | 2026-11-19 14:14:13 |

第 5、6 项与 S11 冻结候选二进制**不同 sha**（3d1cb2ea… / 33625e8c…）：同源码、同逐字命令、同环境重建，差异只在非语义字节；行为与周期两侧都对上（B-G1）。第 7、8 项是 A 冻结二进制的**字节相同副本**（仅改文件名以落入 PATS 命名空间）。

## ④ 替代口径（workroot 非 git 仓库）

- git 原文：`fatal: not a git repository (or any of the parent directories): .git / Stopping at filesystem boundary (GIT_DISCOVERY_ACROSS_FILESYSTEM not set)`（命令 `git -C <workroot> rev-parse --show-toplevel` 与 `status --porcelain`，原文见 raw/identity-raw.txt）。
- 替代 ①②③：① 上述 git 原文 ② 12 件 sha256 + mtime（上表，原件 raw/identity-raw.txt） ③ S9/S11 只读件 4 条 sha 与冻结值逐条一致：

| 只读件 | 冻结值 | 本轮实测 | 结论 |
|---|---|---|---|
| S11 cand_q02.cu | e9af7a4e…c356 | e9af7a4e…c356 | MATCH |
| S11 cand_q06.cu | 35de4ced…9601 | 35de4ced…9601 | MATCH |
| q02 镜像 | 916941cb…4fda | 916941cb…4fda | MATCH |
| q06 镜像 | 94d74347…6d96 | 94d74347…6d96 | MATCH |

## 采样时刻的并发状态

`ps -eo pid,etimes,args | grep -Ei 'rtlsim|vortex|native_nano|Vsim|cucc|ctrl_s12|cand_s12'` → `NONE`（identity 采样前后各一次）。整轮只在 17:10:22–17:21:11 有设备运行，且被 flock 串行化（B/single-instance.md）。
