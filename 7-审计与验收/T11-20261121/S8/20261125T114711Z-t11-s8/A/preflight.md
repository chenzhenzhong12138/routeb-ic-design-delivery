# S8-A 预检记录（A/preflight.md）

开工时刻：2026-11-25T20:01+08:00（WSL 内为 UTC，日志里 12:0xZ = 20:0x+08）。
执行者：implementer（S8-A，round 0）。本文件逐条记录实测命令原文、输出原文、退出码与结论。

## 1. build_root 是否为空（前置条件 2）

命令：Test-Path D:\RouteB-work\T11-S8-20261125T114711Z-t11-s8; (Get-ChildItem -Force $br | Measure-Object).Count
输出：True / 0
退出码：0
结论：目录存在且条目数为 0 —— 未触发 BLOCKED(dir_exists)，允许使用。

## 2. WSL 发行版

命令：wsl -l -v
输出（原文，去掉 UTF-16 间隔）：
  NAME            STATE      VERSION
* Ubuntu-24.04    Running    2
退出码：0
结论：Ubuntu-24.04 / WSL2，Running。满足 prerequisites 1。

## 3. python3

命令：wsl -d Ubuntu-24.04 -- bash -lc "python3 -VV"
输出：Python 3.12.3 (main, Aug 31 2026, 10:18:26) [GCC 13.3.0]
退出码：0
结论：≥3.10，标准库（os/json/hashlib/zlib/argparse/subprocess/re/csv/statistics）齐全，rom12.py / run1.py / norm_console.py 直跑通过。

## 4. RISC-V 工具链（仅用 nm）

命令：wsl -d Ubuntu-24.04 -- bash -lc "riscv64-unknown-elf-nm --version | head -1; riscv64-unknown-elf-objdump --version | head -1; which pgrep"
输出：
  GNU nm (2.42-1ubuntu1+6) 2.42
  GNU objdump (2.42-1ubuntu1+6) 2.42
  /usr/bin/pgrep
退出码：0
结论：nm 可用（rom12.py 用它定位 student_mini_native_session 符号范围），pgrep 可用（单实例检查）。本轮不做 synth/place/route/STA，编译器未被调用。

## 5. 平台

命令：wsl -d Ubuntu-24.04 -- bash -lc "uname -a; head -2 /etc/os-release"
输出：
  Linux LAPTOP-HE7N8DN4 6.18.58.1-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC Tue Oct 27 00:24:11 UTC 2026 x86_64 x86_64 x86_64 GNU/Linux
  PRETTY_NAME="Ubuntu 24.04.5 LTS"
  NAME="Ubuntu"
退出码：0
结论：WSL2 内核 + Ubuntu 24.04.5。

## 6. 可写探针（前置条件 2 的实证）

在 build_root 下实际新建 preflight/ tools/ src/ build/ runs/ out/ images/<q>/ 五级目录，并写入
rom 四份（20:02:50–20:02:51）、仿真运行目录四份（20:03–20:05）、本脚本产物；
所有写入均成功，无权限拒绝。
结论：build_root 可写；本会话 file policy = danger-full-access，未使用任何 sandbox_permissions 申请。

## 7. 只读件拷贝与源未改证明

拷贝（只读源 → build_root），随后对源与副本分别取 SHA256：

| 件 | 源（只读） | 源 SHA256 | 副本 SHA256 | 字节 | 一致 |
|---|---|---|---|---|---:|---|
| Vsim | T11-S7-artifact12-…/preflight/Vsim | aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf | 同左 | 11,848,488 | 是 |
| rom12.py | T11-S7-artifact12-…/tools/rom12.py | 369d4bcf6c265144acdb02184a45459837b0e34225c4bcfae213c072c7d041e6 | 同左 | 5,533 | 是 |
| run1.py | T11-S7-artifact12-…/tools/run1.py | 32608aa900bca99576188bc67dc2daa95242a927548b38f97f206cb0480884bc | 同左 | 6,558 | 是 |
| norm_console.py | T11-S7-artifact12-…/tools/norm_console.py | 873dba0fa71c8dc6885fdc8829bea137d9181e2259fc0c5707a7294d6f407de0 | 同左 | 2,252 | 是 |
| quant_nano.c | T11-S7-followup-…/src/quant_nano.c | 2b58635771f833644211980f0495c2548d31813aef9b74fb134c8c9762729fc2 | 同左 | 11,887 | 是 |
| bios.bin (Q0) | T11-S7-followup-…/build/Q0/software/bios/bios.bin | f19bdb6352b4ce05ce82d314df32e4a39a65cfa4e3486c7f659b8c7652615681 | 同左 | 46,196 | 是 |
| bios.elf (Q0) | T11-S7-followup-…/build/Q0/software/bios/bios.elf | f16d8a4a920b84d310c18daf7cde245cd66e176e937cc9d7fecc3b806e4c3a2d | 同左 | 376,700 | 是 |

另拷（非身份件，供 run1.py 组装运行目录）：preflight/{sim.v, sim_config.js, sim_header.h, sim_init.cpp,
sim_mem.init, sim_mem_1..4.init, sim_sram.init, modules/} 与 images/{q00,q03,q08,q09}/sim_mem*.init，
全部来自 a12 旧 workroot（只读）。images/q00/sim_mem_1.init 抽查 SHA =
99da1f88c1d6cd2d525f95f400e3a1703e41b9292e7b15bf55c5edaf064c4ac7，与 followup 旧 workroot 同名文件逐一相同
（即 Q0/M0 两轮用的是同一批内存镜像，题面差异只经 ROM 进入）。

## 8. 工具脚本硬编码路径检查

rom12.py 仅硬编码题面归档根（/mnt/d/BaiduNetdiskDownload/…/8-本轮实验/CPU-Nano固定ROM-组合冻结12题-…，只读），
root / bid / questions / out 四个参数真实生效（源码 61–71、72–73、89–116 行）；run1.py 全部路径由
--root/--out 推导，无旧 workroot 硬编码。二者照抄使用，未改写（副本 SHA 与源相同）。

## 9. 单实例与时钟

四题串行脚本 run_q0_four.sh（build_root 内，非证据）在每次 Vsim 前后各打一次 pgrep -x -c Vsim，
四次均 before=0 / after=0；PID 26756 / 26782 / 26810 / 26836 各自记录，结束后按 PID 收尾，
未使用 pkill -x Vsim。时间戳以 UTC 记录（2026-11-25T12:03:10Z…12:05:01Z），换本地 = 20:03:10…20:05:01。

## 10. 结论

环境与身份全部符合，未触发 BLOCKED(env) / BLOCKED(identity) / BLOCKED(dir_exists)。开工。
