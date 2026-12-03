# S8-C · C1 预检（GPU 两道留出题）

- 执行者：impl-s8c（implementer，round 0）
- 执行时刻：2026-11-25T21:00+08:00（WSL `date -Is` 实测 2026-11-25T20:57:17+08:00）
- 构建根：`/mnt/d/RouteB-work/T11-S8-20261125T114711Z-t11-s8/gpu/`（Windows: `D:\RouteB-work\T11-S8-20261125T114711Z-t11-s8\gpu\`）
- 结论：**BLOCKED(env)** —— GPU 编译与运行所需的 chipstar（cucc）/ pocl / llvm-vortex 整套工具链在 `9-GPU复现/tools/` 下**已不存在**，只剩 verilator。既不能构建 q02/q06 变体，也不能跑任何 OpenCL 程序。

## 1. WSL 与宿主

命令：`wsl -d Ubuntu-24.04 -- bash <script>`（脚本放在构建根 `gpu/scripts/pf.sh`）

```
=== UNAME ===
Linux LAPTOP-HE7N8DN4 6.18.58.1-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC Tue Oct 27 00:24:11 UTC 2026 x86_64 x86_64 x86_64 GNU/Linux
=== OSREL ===
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
```
退出码 0。

## 2. cucc（编译器）——缺失

任务书给的路径（`/mnt/d/.../9-GPU复现/tools/chipstar/bin/cucc`）：

```
$ ls -l "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/chipstar/bin/cucc"
ls: cannot access '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/chipstar/bin/cucc': No such file or directory
rc=2
$ which cucc
cucc: command not found
```

## 3. 工具链目录实况——只剩 verilator

```
$ find "/mnt/d/.../9-GPU复现/tools" -maxdepth 1 -mindepth 1 | sort
/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/verilator
/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/9-GPU复现/tools/verilator-5.040
$ ls -l "/mnt/d/.../9-GPU复现/tools/chipstar/bin/"      → No such file or directory (rc=2)
$ ls -l "/mnt/d/.../9-GPU复现/tools/pocl/lib/libpocl.so.2.14.0" → No such file or directory (rc=2)
$ ls -l "/mnt/d/.../9-GPU复现/tools/llvm-vortex/bin/clang-20"   → No such file or directory (rc=2)
$ stat tools
2026-11-21 15:24:12.200665300 +0800   ← 目录在 T10（11-21 12:23 构建成功）之后被动过
```

对照：`/home/czz/t7-q0/icd/pocl.icd` 指向
`/mnt/d/.../9-GPU复现/tools/pocl/lib/libpocl.so.2.14.0`（该文件不存在）。
`9-GPU复现/toolchain-downloads.json` 记录过 `chipstar/ubuntu/focal/chipstar.tar.bz2`、`llvm-vortex/...partaa..partac`、`pocl/...tar.bz2` 的下载来源，但仓库内已找不到这些归档（`find 9-GPU复现 -maxdepth 3 -name '*.tar.*'` 无输出）。

## 4. RTLSIM 锁定件——在

```
$ ls -l "/mnt/d/.../9-GPU复现/rtlsim-optimization/"
-rwxrwxrwx 1 czz czz   62825 Nov 19 14:14 build.log
-rwxrwxrwx 1 czz czz 2138824 Nov 19 14:14 librtlsim.so
-rwxrwxrwx 1 czz czz  107528 Nov 19 14:14 libvortex-rtlsim.so
-rwxrwxrwx 1 czz czz    3656 Nov 19 14:14 rtlsim_config.stamp
-rwxrwxrwx 1 czz czz    7475 Nov 19 14:14 rtlsim_rt_config.stamp
-rwxrwxrwx 1 czz czz    1093 Nov 19 14:14 status.json
$ sha256sum libvortex-rtlsim.so
83114d4ca894d95510bda45b1da3d872923f0fde534cc3f6c5eadf0b293a11cf
$ sha256sum librtlsim.so
81028debeff2b9cd2ec1158701f868c27b681cb682b65fc3e997fee38bdc0e8c
```

## 5. 题面镜像——在

```
$ ls -l /home/czz/t10/img/q02 /home/czz/t10/img/q06
img/q02: image.bin 1066432  manifest.json 411  student_mini_native_image.h 5295
img/q06: image.bin 1066432  manifest.json 475  student_mini_native_image.h 5297
$ sha256sum
916941cb2e26280e30be46a82e9769bdd68fa7a44d641171ee16af2da3b34fda  img/q02/image.bin  (1066432 B)
94d7434739bf16bc8c4e488804e5a92cc6a90a1bbf3dfcb2f57e79c2a7976d96  img/q06/image.bin  (1066432 B)
```

manifest 事实：q02 `prompt_tokens=[1,2,46,3]`（4 个，问题「嗨」）；q06 `prompt_tokens=[1,2,18,51,51,82,63,14,80,111,3]`（11 个，问题「今天天气怎么样？」）。两题 `size_bytes` 均 1066432，与 `COURSE_NATIVE_IMAGE_BYTES` 一致。

## 6. 单实例锁与进程

```
$ ls -l /home/czz/t10/*.lock
-rw-r--r-- 1 czz czz 0 Nov 21 12:24 /home/czz/t10/gpu.lock
-rw-r--r-- 1 czz czz 0 Nov 21 12:36 /home/czz/t10/p2.lock
-rw-r--r-- 1 czz czz 0 Nov 21 12:02 /home/czz/t10/sim.lock
$ ps -eo pid,etimes,args | grep -Ei 'rtlsim|vortex|Vsim|native_nano'
（无匹配，仅 grep 自身）
$ 运行前后各取一次：均为空
```
→ WSL 侧无任何 GPU/rtlsim/Vsim 进程占用；单实例条件满足（本次也从未起进程）。

## 7. 既有 T10 二进制为何不能直接复用——动态库缺失

```
$ ldd /home/czz/t10/work/gpu/ctrl_00
        libOpenCL.so.1 => /lib/x86_64-linux-gnu/libOpenCL.so.1 (...)
        libCHIP.so => not found
$ ldd /home/czz/t10/work/gpu/port_00 | grep 'not found'
        libCHIP.so => not found
```
`libCHIP.so` 原本在 `tools/chipstar/lib` 下，随工具链一起消失。因此连 T10 已构建好的 ctrl_00/port_00 也无法加载，更不可能跑到 OpenCL 初始化为止。

既有二进制（只读，仅记录）：
```
2650f38c9e358fa54406684a931668afbfe74b63f9741877ea6c6355fd6cca25  141840 B  ctrl_00
3275f9336d664a073bc13d6dc7c32eb273453563af0a3ea594c38ea284e6f1fb  154128 B  port_00
```

## 8. 一句结论

RTLSIM 锁定件与题面镜像齐全、单实例条件成立，但**编译侧（cucc/chipstar/libCHIP.so）与运行侧（pocl/libpocl.so）同时缺失**，C3 构建与 C4 串行运行都无法启动 → 本包报 **BLOCKED(env)**，不产出任何 GPU 数字。
