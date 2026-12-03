# B 包修复轮 r1（文档三处）

    round: 1    时间: 2026-11-25T00:19:32+08:00    未启 Vsim

## 改动（只在允许的三个文件内）

| 文件 | 旧 SHA256 | 新 SHA256 |
|---|---|---|
| README.md | 55dc39f3264e7823c71b286ddd91a9c0eb3bcd3044b049d925ed398d9d23a38d | e2d795bd87b9599543c22a52cd6b5731a72eaebce496a2013d6d0742e6a62759 |
| env/requirements.md | 50ac2c8bdade6821d5f41c6de72b95907df52ffafe0edc602c9b1d996319d8c6 | aff11eec9ab152c9103d4742fd452d657f977e3699b529555981dcd2fa9ab03c |
| manifest.json | 重出（round=1、frozen_at=真实落盘时间、加 repair 字段） | 见文件 |

内容改动：

1. **README §3**：工具链口径由"不需要 riscv 工具链"改为
   - 必需：WSL Ubuntu-24.04、python3 ≥3.10（仅标准库）、procps(pgrep)、包内 bin/Vsim；
   - 按需：riscv64-unknown-elf-gcc **13.2.0**（只用其 riscv64-unknown-elf-nm 读 bios.elf 符号表）——仅当重生 q09 以外题目的 ROM 时需要；只跑包内 images/q09 的 q09 不需要。
2. **README §5** 新增第 8 条：`DEFAULT_ARCH` 指向归档题面 `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703`，只读、不在包内、可 `--arch` 覆盖，是包内唯一硬编码绝对路径。
3. **env §1**：删除"不需要 riscv 工具链"，改为按需表述；依赖表新增一行 riscv64-unknown-elf-gcc（按需，仅 nm）。
4. **env §3**："README 已声明"改为"README §5 第 8 条给出同一条声明，两侧口径一致"，与实际内容对齐。
5. **manifest.json**：round=1；frozen_at=2026-11-25T00:19:32+08:00（≤ 落盘时刻 00:19:32，非未来时间）；只重算 README.md 与 env/requirements.md 两条；新增 repair 字段。

## 自检

| 检查 | 结果 |
|---|---|
| 只改 3 个文件（49 条 SHA 与旧表逐条相同） | **mismatch = 0**（49/49 相同） |
| 工具链表述（README / env 都含 按需 · 仅 nm · 仅重生非 q09 题目） | 通过（两处均含 `riscv64-unknown-elf-nm`、`按需`、`q09 以外`） |
| DEFAULT_ARCH（README 有声明，env 引用一致） | 通过 |
| frozen_at ≤ 落盘时刻 | 00:19:32+08:00（落盘同一秒；宿主时钟 00:19:32） |
| 未跑仿真 | 本轮未启动 Vsim；`pgrep` 未新增进程 |
| 未动 source/tools/bin/images/results/docs/repro/log.md | 是 |
| 未删文件、未提权 | 是 |

## 未修的两项 residual（按指示不处理）

tester 另列的两项文档级 residual 本轮**未动**（不在本次授权范围，留待 planner 决定）。
