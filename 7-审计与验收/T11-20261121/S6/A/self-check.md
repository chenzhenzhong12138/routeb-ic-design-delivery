# S6-A · A5 自检

生成: 2026-11-23T19:46+08:00（冻结前最后一步）

| 检查项 | 判据 | 实测 | 结论 |
|---|---|---|---|
| `S6/` 全树大小 | ≤ 20 MiB | 140 KiB（21 个文件） | PASS |
| 交付树内构建/运行产物 | 无 `*.o / *.elf / *.vcd / Vsim / sim_rom.init / sim_mem*.init / *.bin` | `find` 命中 0 | PASS |
| 残留进程 | `pgrep -x -c Vsim` = 0、`native_nano` = 0 | 0 / 0（四次运行前后均为 0/0） | PASS |
| `.sv/.v` 未改 | 本会话开始（19:32）后无任何 `.sv/.v` 被写入 | 全树 1199 个 `.sv`、903 个 `.v` 中，mtime 晚于 19:30 的：0 个 | PASS |
| manifest 可解析 | `json.load` 成功，字段齐全 | `JSON_OK frozen STABLE 13` | PASS |
| 产出清单 | 任务书 §4 的 10 项 | 全部存在（见下） | PASS |

## 交付清单（相对 `S6/A/`）

    identity.md
    src/V6_nano.c            src/sha256.txt
    builds.csv               runs.csv
    runs/a-r1|a-r2|a-r3|b-r1/{console.log,console.norm,console.norm.digest}
    reproducibility.md       symbols-v6.csv
    build-commands.md        self-check.md
    candidate/manifest.json  candidate/notes.md

## 说明

- 交付树内只有文本：Markdown / CSV / console 文本 / 源码副本。构建产物（`bios.bin`、`sim_rom.init`、`bios.elf`）全部留在 `D:/RouteB-work/T11-20261121-S6/{a,b}/build/` 下，未进交付树。
- `.sv/.v` 检查用的是 mtime（本机无 git 仓库，`git status` 不可用），这能证明本会话没有写过任何 `.sv/.v`，但无法与历史基线逐字节比对；抽样 SHA 见下方，供后续复核。

    抽 3 个 .v 的 sha256（与本次会话无关的历史文件，未改）：
    dbc2ff3abf456f03b28ff16d26a402a3c794797b480a0fb4d1fbc1cb87dc52e9  .../macros-blackboxes.v
    88eaee9f0c480065545479143bfef1e3186a5d97e4a7f79b8c57ad57637cdfeb  .../sky130_sram_1kbyte_1rw1r_32x256_8.v
    2172abc41cd54fbf51fabdfafabe341f761cb2f43a65707fe99f74b8df54b8a7  .../sky130_sram_1kbyte_1rw1r_8x1024_8.v
