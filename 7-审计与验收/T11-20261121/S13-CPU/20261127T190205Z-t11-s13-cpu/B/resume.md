# S13-B · 下一轮恢复入口（B/resume.md）

```
给他人的一句话：本包只有静态产物；编译与实测一步没做。
你要做的只有三件事：把构建树搬到 run 目录并换根 → 用候选源覆盖后 make → 跑 tools/run_s13.sh。
```

## 0 先确认你手上有什么

| 件 | 路径 | 状态 |
|---|---|---|
| 已冻结候选源 | `<run>/src/candidate/M0_candidate.c` sha256 `8054299774836b01e247a03e80a81ce82c21436d35414147cfc6890444ad1d7a` | 未编译 |
| 补丁 | `<run>/src/candidate/candidate.diff` 4 hunks / 91 行（口径：`wc -l` 计 diff 文件全部行 = 2 行文件头 + 4 行 `@@` 头 + 85 行正文；不含末尾空行） | 可无损还原候选 |
| 测量脚本 | `<run>/tools/run_s13.sh` | 未执行 |
| 计数 | `EV/B/counts.csv`、`EV/B/estimate.csv`、`EV/B/cost-model.md` | 静态 |
| 逐 hunk 说明 | `EV/B/notes.md` | 含未编译声明 |

`<run>` = `D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\relay-runs\20261127T190205Z-s13-cpu`
`EV` = `D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\S13-CPU\20261127T190205Z-t11-s13-cpu`

## 1 三步恢复

1. **搬构建树 + 换根**：把 `D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup\{build\M0,course}` 拷到
   `<run>\build\`，把里面所有 `/mnt/d/RouteB-work/T11-S7-followup-20261124T071008Z-t11-s7-followup` 换成新根。
   判据：`grep -rl "T11-S7-followup-20261124T071008Z" <run>/build | wc -l` = 0。
2. **覆盖源 + make**：`cp <run>/src/candidate/M0_candidate.c <run>/build/course/software/student_mini_native_nano.c && make clean && make`。
   判据：gcc 13.2.0、make 退出码 0、产出 bios.elf/bios.bin 并记 SHA。
3. **跑协议**：`bash <run>/tools/run_s13.sh <包根> M0 02,06 <run>/runs/s13b-M0`，再用 CAND 跑一遍。
   判据：两条命令退出码 0；digest 与锚点对照（`B/protocol.md` §2）。

## 2 每步失败往哪落

| 现象 | 落点 |
|---|---|
| `wsl.exe` 仍被拒（Wsl/E_ACCESSDENIED） | 直接 BLOCKED(env)，附原文；**不要**找替代工具链 |
| 换根后 make 找不到路径 | 逐个核 variables.mak 的 4 个绝对路径变量 |
| **编译报错** | 按 `B/notes.md` 的 hunk 表定位；4 个 hunk 互相独立，删出错的那个，**优先保 M1/M2/M4** |
| 编译过但 digest 不一致 | 先删 M3（唯一用位提取的 hunk），再跑；仍不一致再删 M2→M4→M1，二分定位 |
| digest 一致但变慢 | 直接看 M1 是否每步走全量路径（这正是 `estimate.csv` 里 M1 的结构风险）；变慢超 5% 判回退 |
| 跑出 `[run_s13][FATAL]` | 按提示修（Vsim 未清零 / 输出目录已存在 / 缺 bin 或 tools），**不改脚本绕检查** |

## 3 不要做的事（承接 profile §6/§9）

- 不要改 `M0-candidate/**`、不要重跑/重封存封存证据、不要写 `验收结论.json`、不要动 HTML 与 INDEX。
- 不要把 `[推算]` 的区间当结果登记：收益只能来自本轮实测的 `封存M0 − CAND`。
- 不要改 `.sv/.v`、不要跑 synth/place/route/STA。

## 4 本包明确没做完的事（交接清单）

| # | 事项 | 为什么没做 |
|---|---|---|
| 1 | 编译候选 | 本机无 riscv64-unknown-elf-gcc / make（preflight §4） |
| 2 | 跑 q02/q06、对 digest | WSL 被沙箱拒绝（R1）；Vsim 是 Linux ELF64 |
| 3 | CTRL 臂 δ_layout | 同 1、2 |
| 4 | M1 峰值是否逐 step 上升 | 需要插桩或跑一次才能看；本包只能给"若上升则收益 0"的条件 |
| 5 | M3 位提取的 -0.0 边角 | 需要实跑覆盖 256 个 logits 值 |
