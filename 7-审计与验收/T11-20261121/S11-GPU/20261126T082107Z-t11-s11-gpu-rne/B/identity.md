# B/identity.md · B 包来源绑定（E1）

> 采样时刻：**2026-11-26T17:46:48+08:00**（§3 表）与 **2026-11-26T17:48:53+08:00**（§1 运行窗口内取样）。
> 全部为本包自己实测；不转述 manifest。采样脚本：scripts/s11b_identity_audit.sh、scripts/s11b_maps.sh（均已列入 frozen_evidence）。
> **本轮未重编**：四个二进制的 mtime 仍是 17:18:44–17:18:52（r0 构建时段），sha 与 r0 清单逐条相同（见 §4）。

## 1. 实际加载的 RTLSIM 二进制路径（**运行窗口内** /proc 取样，不是推测）

在两个 run 窗口内对正在运行被测进程取 /proc/&lt;pid&gt;/maps，实测映射如下（2026-11-26T17:48:53+08:00，被测进程
pid=625、etimes=36 s、argv=.../bin/cand_q02 /home/czz/t10/img/q02/image.bin）：

| 实际映射的库（绝对路径） | 说明 |
|---|---|
| /mnt/d/.../9-GPU复现/rtlsim-optimization/**librtlsim.so** | 本轮 RTLSIM 主体（maps 中 5 个映射段） |
| /mnt/d/.../9-GPU复现/rtlsim-optimization/**libvortex-rtlsim.so** | Vortex RTLSIM 前端（NEEDED librtlsim.so） |
| /mnt/d/.../9-GPU复现/vortex/third_party/ramulator/libramulator.so | 访存模型（ramulator.stats.log 的来源） |
| /home/czz/t11s9gpu-.../tools/pocl/lib/libpocl.so.2.14.0 | OpenCL 实现（ICD 注册目标） |
| /home/czz/t11s9gpu-.../tools/chipstar/lib/libCHIP.so | chipstar 运行时 |

装载链（可复核）：
1. 可执行二进制只直接依赖 libOpenCL.so.1（系统）与 libCHIP.so（chipstar）——**ldd 里看不到 rtlsim**，
   因为 rtlsim 是 ICD 装载后由 pocl 的后端在运行时 dlopen 的（这点必须写清，否则容易误判）。
2. ICD 注册表：OCL_ICD_VENDORS=/home/czz/t11s9gpu-20261125T195013Z/icd，该目录下 pocl.icd 内容为
   /home/czz/t11s9gpu-20261125T195013Z/tools/pocl/lib/libpocl.so.2.14.0。
3. 运行时 LD_LIBRARY_PATH 前三段依次为：
   /home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu、/mnt/d/.../9-GPU复现/rtlsim-optimization、/mnt/d/.../vortex/third_party/ramulator。
4. ldd libvortex-rtlsim.so 解析出 librtlsim.so → /mnt/d/.../9-GPU复现/rtlsim-optimization/librtlsim.so（绝对路径）。
5. §1 表的 /proc maps 是最终判据：**实际加载的 RTLSIM 就是 9-GPU复现/rtlsim-optimization 下的这两个 .so**。

SHA256：librtlsim.so = 81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c（2,138,824 B）；
libvortex-rtlsim.so = 83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf（107,528 B）。

## 2. 版本 / 构建串

**结论：无版本串（仅符号名）。** 查过的地方与结果（逐条列，避免"没查就说没有"）：

| 查的地方 | 命令 | 结果 |
|---|---|---|
| 动态段 SONAME/NEEDED | readelf -d librtlsim.so | 无 SONAME；NEEDED = libramulator.so / libstdc++ / libm / libgcc_s / libc / ld-linux-x86-64 |
| 动态段 SONAME/NEEDED | readelf -d libvortex-rtlsim.so | 无 SONAME；NEEDED = librtlsim.so / libstdc++ / libgcc_s / libc / ld-linux-x86-64 |
| .comment | readelf -p .comment 两件 | 只有 GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0（编译器版本，**不是**库版本） |
| 版本样式字符串 | strings \| grep -Eio 'v[0-9]+\.[0-9]+\.[0-9]+\|git[0-9a-f]{7,}\|build[^ ]{0,20}\|RTLSIM[^ ]{0,20}\|VX_[A-Z_]{3,30}' | 只出 VX_* 类型/符号名（VX_allocator、VX_cache_mshr、VX_csr_unit、VX_fetch …）与 build-id；**无 semver、无 git 描述串** |
| 文件名/路径 | ls 目录 | 无版本后缀 |

因此本包对 RTLSIM 的身份认定**只靠 sha256**，不靠版本串。这一点按 profile §6.2 E1 的口径可接受（E1 要求"版本/构建串**有就给原文**"）。

## 3. 每件被绑定物的 SHA256 / 字节数 / mtime

采样命令（逐字，对一个文件）：
`sha256sum F; stat -c %s F; date -d @$(stat -c %Y F) -Is F`
采样时刻：2026-11-26T17:46:48+08:00（mtime 为 ISO8601 带时区）。

| # | 物 | sha256 | 字节 | mtime |
|---|---|---|---|---|
| 1 | bin/ctrl_q02（控制 q02） | d625c2a1c66222610b69390c3db26430fd381dfcd59cd69a5d7bf8cab6b27473 | 154,120 | 2026-11-26T17:18:44+08:00 |
| 2 | bin/ctrl_q06（控制 q06） | 2f1f7f8d0dfee40c4e6a2647d4e7332d19047c702dda81639e5df4243ce68db0 | 154,128 | 2026-11-26T17:18:47+08:00 |
| 3 | bin/cand_q02（候选 q02） | 3d1cb2ea4afd1607c257403171782196d94bfd47b5d84bb75845e5b0a058b7cf | 154,128 | 2026-11-26T17:18:49+08:00 |
| 4 | bin/cand_q06（候选 q06） | 33625e8c10d6fa8aac7f1049b82b8fbc4c8131c8b8832524bc95452668c101ee | 154,128 | 2026-11-26T17:18:52+08:00 |
| 5 | /home/czz/t10/img/q02/image.bin | 916941cb2e26280e30be46a82e9769bdd68fa7a44d641171ee16af2da3b34fda | 1,066,432 | 2026-11-21T12:00:36+08:00 |
| 6 | /home/czz/t10/img/q06/image.bin | 94d7434739bf16bc8c4e488804e5a92cc6a90a1bbf3dfcb2f57e79c2a7976d96 | 1,066,432 | 2026-11-21T12:00:36+08:00 |
| 7 | S9 父版 gpu/src/port1_q02.cu | 549e7da10b547ebb078055fc53b3e07162b9483c4a4eb67a48900fa8c5cd0d1a | 30,742 | 2026-11-26T04:50:57+08:00 |
| 8 | S9 父版 gpu/src/port1_q06.cu | 56c2dba2eb02b101bc24eb3d827d07765f9effabe73d206ca57200293d0f8f79 | 30,744 | 2026-11-26T04:50:57+08:00 |
| 9 | B/src/cand_q02.cu（候选源码快照） | e9af7a4eacc9bbf2af687d145903475e96648ba8d784c2d4f68b33a0e577c356 | 32,325 | 2026-11-26T17:35:08+08:00 |
| 10 | B/src/cand_q06.cu（候选源码快照） | 35de4ced3e9c31ca044e3033cd270187bba8feb3475e4c178a91b221a3299601 | 32,327 | 2026-11-26T17:35:08+08:00 |
| 11 | rtlsim-optimization/librtlsim.so | 81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c | 2,138,824 | 2026-11-19T14:14:15+08:00 |
| 12 | rtlsim-optimization/libvortex-rtlsim.so | 83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf | 107,528 | 2026-11-19T14:14:13+08:00 |

第 9/10 行 mtime 17:35:08 是**拷贝进证据根的时刻**（脚本 shutil.copyfile 未保留源 mtime），
源文件在 A 冻结目录里；两者 sha 与 A 清单逐位相同，故这条 mtime 只说明"证据快照的落盘时刻"。

## 4. git 项（profile §6.2 E1 替代口径①②）+ 未重编证明

**实测原文**（cwd = workroot，命令与输出逐字，未做任何改编）：

```
$ git rev-parse HEAD
fatal: not a git repository (or any parent up to mount point /mnt)
Stopping at filesystem boundary (GIT_DISCOVERY_ACROSS_FILESYSTEM not set).
rc=128
$ git status --porcelain (head -40)
fatal: not a git repository (or any parent up to mount point /mnt)
Stopping at filesystem boundary (GIT_DISCOVERY_ACROSS_FILESYSTEM not set).
status_pipe_rc=0
```

→ 与 planner、A 包两次实测一致：workroot 不是 git 仓库。按 E1 替代口径，第四项改为「①实测原文入证据（本节）+ ②每件被绑定文件 SHA256 与 mtime（§3）+ ③只读上游 sha 逐条一致」。

**只读上游 S9 工作根 4 件 sha 逐条一致**（实测，2026-11-26T17:46:48+08:00）：

| 文件 | 实测 sha256 | 对冻结值 |
|---|---|---|
| S9 gpu/src/port1_q02.cu | 549e7da10b547ebb078055fc53b3e07162b9483c4a4eb67a48900fa8c5cd0d1a | MATCH |
| S9 gpu/src/port1_q06.cu | 56c2dba2eb02b101bc24eb3d827d07765f9effabe73d206ca57200293d0f8f79 | MATCH |
| S9 gpu/bin/port1_q02 | 651040bc6583dc0f970d96070deab47734ff39a5fb9cddb19c7560d3b5d969b5 | MATCH |
| S9 gpu/bin/port1_q06 | 086b9b5235d4723f7a412bf6ad3c31ad6b144b9c5241dc1e4af1e4928daab290 | MATCH |

**未重编证明**（r1 修复轮的关键约束）：四个被测二进制 mtime 全部落在 2026-11-26T17:18:44–17:18:52（r0 构建时段），
r1 只做重跑采样；脚本开头还有一道机械闸门：按 r0 清单逐条算 sha，四个全 MATCH 才继续（否则 exit 3），
实测输出 `BINARY_UNCHANGED=True`（logs/run-r1-console.txt 首段）。

## 5. 本轮明确没能核到的（如实列出）

1. 两张题镜像的实物 mtime/sha 只能在 WSL 侧采（Windows 侧不可达）；本节 §3 第 5/6 行即 WSL 侧实测值。
2. RTLSIM 两件 .so 无版本串，无法把 sha 与某个上游 tag 对应；只能用 sha 绑定（§2）。
3. workroot 非 git 仓库，无法用 commit 绑定证据（§4 已给原文）。

> 采样脚本：`scripts/s11b_identity_audit.sh`（§2/§3/§4）、`scripts/s11b_maps.sh`（§1，运行窗口内取样）。
> 原始输出：experiment_root/logs/identity-audit-r1.txt、logs/run-r1-console.txt（§1 段）、logs/maps-r1.txt。
