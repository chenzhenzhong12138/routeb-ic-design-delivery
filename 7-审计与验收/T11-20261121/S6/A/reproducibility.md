# S6-A · V6 单会话复现性判定（F2）

生成: 2026-11-23T19:41+08:00
判定：**STABLE**

一句话：两个互不相干的构建根（a、b）各独立构建一次、各跑一次，`session / instructions / ibus / dbus` 四值逐值相同（差 0 cycle），`bios.bin` 与 `sim_rom.init` 的 SHA 也相同；同一二进制（a 根）再跑 2 次复核，跑次噪声为 0。

## 1. 五列对照表

| 项 | a-r1 | a-r2 | a-r3 | b-r1 | S4-B0（S4 记录值） |
|---|---|---|---|---|---|
| rom_bytes | 46524 | 46524 | 46524 | 46524 | 46524 |
| bios_sha | 56bf2972…ef2fd | 同 | 同 | 同 | 同 |
| init_sha | 431eaf5c…b983 | 同 | 同 | 同 | 同 |
| session | 5,936,571 | 5,936,571 | 5,936,571 | 5,936,571 | 5,936,571 |
| instructions | 3,623,303 | 3,623,303 | 3,623,303 | 3,623,303 | 3,623,303 |
| ibus | 1,331,584 | 1,331,584 | 1,331,584 | 1,331,584 | 1,331,584 |
| dbus | 874,466 | 874,466 | 874,466 | 874,466 | 874,466 |
| digest | `1b815094…c868e7d8` | 同 | 同 | 同 | 同 |
| count,p1,p2,p3 | 5, 1, 4, 26 | 同 | 同 | 同 | 同 |

完整 SHA 与逐次 wall_ms、pgrep 见 `runs.csv`；原始 console 在 `runs/<run_id>/`。

bios.bin 全 SHA：`56bf297210ab64a1ebdc3299d4661b089a44f29781bbdd1aef2999914f5ef2fd`；sim_rom.init 全 SHA：`431eaf5ceeab3aa8822ee403760adf7fa5e2e1b1965255c4a689f4179f2cb983`；digest 全 SHA：`1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8`。

## 2. F1（位精确）

4/4 份 `console.norm` 的 sha256 == `1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8`；4/4 份 `STUDENT_NATIVE_CPU_COMPLETE count=5 p1=1 p2=4 p3=26`。无作废运行。

## 3. 跑次噪声

a 根同一二进制 B0a 连跑 3 次（a-r1/r2/r3）：四值全同、digest 全同 → **run_noise_cycles = 0**。
这与 S4 记录的「跑次噪声 0」一致；本包只复核其仍然成立，未复用 S4 的任何 console 或 build 产物。

原始 `console.log` 的 sha256 四次互不相同（日志里含与本次运行相关的输出），归一化后 `console.norm` 四次相同——说明归一化只抹掉与 CPU 计数无关的差异，不影响本判定。

## 4. F2 判定

| 比较 | 结论 |
|---|---|
| a 根 B0a vs b 根 B0b：session / instructions / ibus / dbus | 差 0、0、0、0 cycle → 相同 |
| a 根 B0a vs b 根 B0b：bios.bin / sim_rom.init | SHA 逐字节相同 |
| 判定 | **STABLE** |

构建侧：两次构建来自两个独立根（a、b 各自持有 chain/src/tools/course/preflight 的完整副本，`diff -rq` 五个目录全部 IDENTICAL，无共享目录），构建时间戳不同（19:37:28 与 19:37:55）。

## 5. 与 S4-B0 的对照

四值与 S4-B0 记录相同（5,936,571 / 3,623,303 / 1,331,584 / 874,466，digest 亦同），因此**未触发** `STABLE_BUT_S4_MISMATCH`。
即便如此，本包的所有数字都来自本包 2026-11-23 的重新构建与重新运行，S4 的数值仅作对照列，未被当作本包数据引用。

## 6. 判据边界（照抄任务书，一字未改）

> STABLE 只排除了构建/运行不可复现，不排除布局抽签；V6 是不是收益要等 B 的等大配对。**严禁**写成「V6 的 −17.37% 是稳定收益」。

本判定不构成任何收益声明：STABLE ≠ 收益稳定。V6 是否值得替换 V5，取决于 B 包在等大配对（同 T 口径）下的测量，不由本包回答。

## 7. 数据来源声明

- 4 份 console 全部由本包 `s6_run_one.sh` 在 `D:/RouteB-work/T11-20261121-S6/{a,b}/s6runs/` 下产生；运行目录每次全新复制，`sim_rom.init` 来自本包 `build/B0a`、`build/B0b`。
- 本包未读取、未复制、未引用 `S4/build/B0` 或 S4 的任何 console；`S4/B/bare.csv` 与 `S4/A/pin/bare.csv` 只作为第 1、5 节的对照列被引用。
- 构建与运行全部在交付树外（`D:/RouteB-work/T11-20261121-S6/`）完成；交付树内只有文本与 console 文本（`S6/` 全树 96 KiB）。

## 8. 已做 / 未做

- 已做：A0 身份核对（含 V5+patch=V6 旁证）、A1 双根建立与 `diff -rq` 自证、A2 两次独立构建、A3 四次串行运行（每次前后 `pgrep -x -c Vsim` = 0/0）、A4 比对与符号表。
- 未做（任务书禁止或不需要）：未改任何 `.sv/.v`，未跑 synth/place/route/STA，未改 V6/V5/combo 源码，未重建 Vsim，未在交付树内构建，未同时跑两个 Vsim。
- 构建过程偏差（如实记录）：首次两轮构建的产物 SHA 与最终一致，但脚本最后写 `out/build_<bid>.json` 时因根内没有 `out/` 目录而 rc=1；补建 `out/` 后整套重跑，`builds.csv` 记的是 rc=0 的那一次。
