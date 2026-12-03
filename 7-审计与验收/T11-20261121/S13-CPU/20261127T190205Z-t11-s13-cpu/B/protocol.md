# S13-B · 可执行测量协议（B/protocol.md）

```
task_id: S13-B  状态: 只写不跑（本包禁止仿真，profile §12 R1）
脚本: <run>/tools/run_s13.sh（未执行）
```

## 1 三步恢复（下一轮照着做，不要跳步）

### 第 ① 步 · 建构建树并换根

```
源: D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup\build\M0   (≈275 MB)
    D:\RouteB-work\T11-S7-followup-20261124T071008Z-t11-s7-followup\course       (≈0.1 MB)
目标: <run>\build\M0、<run>\build\course
```

把构建树里出现的旧根 `/mnt/d/RouteB-work/T11-S7-followup-20261124T071008Z-t11-s7-followup`
**逐文件替换**为新根 `/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261127T190205Z-s13-cpu`
（replace 范围：variables.mak、*.d、make.log 之外的重建入口脚本；不要改 .o/.elf/.bin）。

**判据**：`grep -rl "T11-S7-followup-20261124T071008Z-t11-s7-followup" <run>/build | wc -l` = 0。
**失败落点**：若替换后 make 报"路径不存在"，回到第 ① 步逐个核对 variables.mak 的 4 个绝对路径变量。

### 第 ② 步 · 换源 + 编译

```
cp <run>/src/candidate/M0_candidate.c <run>/build/course/software/student_mini_native_nano.c
cd <run>/build/course/software && make clean && make
```

**判据**：`riscv64-unknown-elf-gcc --version` 打印 13.2.0；make 退出码 0；产物里
```
sha256sum bios.elf bios.bin
```
两条都记下来（**候选的 SHA 一定与封存 M0 不同**，这是正常的：源改了；正误由逐位 digest 判，不由二进制 SHA 判）。

**失败落点**：编译报错 → 报错落到哪个 hunk 就删哪个 hunk（4 个 hunk 互相独立），M1/M2/M4 优先保。

### 第 ③ 步 · 跑协议

```
cd <run>
bash tools/run_s13.sh <包根> M0   02,06 <run>/runs/s13b-M0
bash tools/run_s13.sh <包根> CAND 02,06 <run>/runs/s13b-CAND
```
（`<包根>` = 含 `bin/<BID>/bios.elf`、`tools/`、`sim_mem*.init` 的包根；M0 与 CAND 各编一份 bin 目录。）

**判据**：两次调用都退出码 0；每次运行前后 `pgrep -x -c Vsim` = 0；每题产出 `run.json` 与 `console.log`。
**失败落点**：`[run_s13][FATAL]` 会打印原因（已有 Vsim / 输出目录已存在 / 缺 bin 或 tools），按提示修，不要改脚本绕过检查。

## 2 锚点表（封存值逐字，来自 S7-artifact12/A/runs/M0/q0x/run.json `[封存]`）

| 题 | digest（sha256） | session cycles | TTFT（step0 elapsed） | decode（每 token 均值） | instructions | ibus_bytes | dbus_bytes |
|---|---|---:|---:|---:|---:|---:|---:|
| q02 | `324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0` | 3,260,783 | 1,485,680 | 591624.3333333334 | 1,747,453 | 1,214,336 | 457,124 |
| q06 | `88953f841b504d473bc17f6ce5648ef3d265a7e1e2c0abb02ad46230399428c0` | 11,951,180 | 3,654,347 | 829660.3 | 6,238,699 | 5,025,568 | 1,539,824 |

**逐字复制说明（round1 · D3）**：上表 `decode` 两列是 run.json `decode` 字段的**全精度原值逐字复制**（q02 `591624.3333333334`、q06 `829660.3`），不四舍五入、不留两位小数；其余数值的千分位只为人读。取值出处（可逐行复核）：
- q02：`T11\S7-artifact12\20261124T095634Z-t11-s7-artifact12\A\runs\M0\q02\run.json` → 第 50 行 `"cycles": 3260783`、第 67 行 `"ttft": 1485680`、第 68 行 `"decode": 591624.3333333334`
- q06：同路径 `...\q06\run.json` → 第 99 行 `"cycles": 11951180`、第 123 行 `"ttft": 3654347`、第 124 行 `"decode": 829660.3`

配套锚点（同一 run.json）：

| 题 | steps | tokens | ops1/ops2/ops3 | complete_line |
|---|---:|---|---|---|
| q02 | 4 | 23,52,109,4 | 81,289 / 87,644 / 520,358 | `count=4 p1=1 p2=3 p3=14` |
| q06 | 11 | 67,69,84,97,90,56,71,51,82,8,4 | 274,597 / 477,591 / 1,555,164 | `count=11 p1=1 p2=10 p3=42` |

**这三张表是判定"候选有没有把数算坏"的唯一依据。任何与它们不一致的新数字，先当失败处理，不许当收益。**

### 2.1 脚本内 ANCHORS 表（12 题锚点 + 缺锚点策略，round2 · E1）

`tools/run_s13.sh` 顶部写死 `declare -A ANCHORS`，12 题一个不落。**表内每个值都是封存值的逐字复制，不是推算**：

| 题 | 封存 digest |
|---|---|
| `q00` | `b32cfaa817060a9f8135ce97cf63b9745d394ffd5f36ba5a0415ee263ba7a5b6` |
| `q01` | `faf7a43557be8fc0a4efd1240caa3f59547d6884f4c983f9804ef406501c860c` |
| `q02` | `324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0` |
| `q03` | `bb19729f2e93869f8f57056de133bf0478b0e035d32ca43911151c8a9a5796d5` |
| `q04` | `1c1f52e5f0fc6bed5cc1562fc97ae4341039b2fd01bab7203ef71a58e5f061a3` |
| `q05` | `0ca6d6f091244c4e74c83fba50d79acf2932494bd1b9aa50938f3957c70bfbac` |
| `q06` | `88953f841b504d473bc17f6ce5648ef3d265a7e1e2c0abb02ad46230399428c0` |
| `q07` | `d9c3b34efe828ba50b4c1443bbfc638ff7220b4a92e7aa5c71120438e6023119` |
| `q08` | `57d5ba63ff45789e354b95e33ac6a4f33319e4c295c2acadc828b131ece438e2` |
| `q09` | `c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e` |
| `q10` | `80caa89102eb76f039b2fb15b10a6d99e0a032b2aa96a8ae97774978c9dc350c` |
| `q11` | `c6bc4e13ea0eb5d2c5192464bc30dfe57095f4c9aa4bd36b35d725629682b734` |

来源路径（逐题同一个目录，`digest` 字段）：`T11/S7-artifact12/20261124T095634Z-t11-s7-artifact12/A/runs/M0/<qXX>/run.json`（q00–q11 共 12 份）。
表内**没有空项**：12 题都能静态抄到，所以本轮不需要 `# TODO`；将来扩题若某题读不到封存值，就在表里留空并写 `# TODO: 从封存记录补`。

缺锚点的行为：

- **默认大声失败**：打印 `ANCHOR_MISSING q=<题号>` 到 stderr 并 `exit 1`，整轮中止。宁可停，不许静默跳过——否则扩题时坏 digest 会漏过去，"逐位一致"退化成人工检查，协议就不成立了。
- **唯一例外**：显式加 `--allow-missing-anchor`，此时只打 `WARN` 并继续。**该开关只允许用于摸底/冒烟，不得用于任何验收结论**；带该开关跑出来的 CSV 与 run.json **不得进入验收证据**。
- 有锚点的题一律对每个成员（M0 / CTRL / CAND）断言，不符即 `exit 1`。

## 3 判定规则（按顺序判，前面的优先）

1. **位一致优先**：候选每题 `digest` 必须与锚点**逐字相同**，且 `tokens` 数组逐项相同、`n_hidden/n_logits` 相同。任一不同 → **digest 不等即判该成员无效，不得继续比较周期**，该成员直接退出本轮（M0 / CTRL / CAND 三个成员按同一锚点断言；`tools/run_s13.sh` 已内置该断言，不符即 `exit 1` 并把实际值/期望值打到 stderr）。
2. **同源重编地板 δ_layout**：先用**未改动的 M0 源**重编一份 CTRL 臂跑 q02/q06，记录 `Δ_ctrl`（= 封存 M0 − CTRL）作为落位漂移。**|Δ_cand| ≤ |Δ_ctrl| 且无构造性论证 ⇒ 判"未能判定"，不登记收益**（profile §4）。
3. **增益登记**：`Δ = 封存M0 − CAND`（正数=更快），逐题逐指标给原始值，题集合计用逐题原始值求和，**不换算百分比**（profile §4）。
4. **回退红线**：任一题 session / TTFT / decode 回退 **> 5%** ⇒ 候选退出（F3）。
5. **重复性**：M0 与 CAND 各重复 1 次，同二进制两次 `cycles` 必须逐周期相同（Vsim 是确定性仿真）；不同 ⇒ 先查 `pgrep` 与 ROM 是否被串改，不是"噪声"。
6. **判 BLOCKED 的条件**：WSL / 工具链 / 构建树任一不可用 → 立即 BLOCKED(env)，附命令原文与退出码，**不许换未验证工具链、不许伪造运行数字**。

## 4 记录格式

每题一行，写进 `per-question.csv`：

```
member,q,metric,value,unit,source_path
M0,q02,session_cycles,3260783,cycles,runs/s13b-M0/runs/M0/q02/run.json
M0,q02,ttft_cycles,1485680,cycles,...
M0,q02,decode_cycles_per_token,591624.3333333334,cycles/token,...
M0,q02,instructions,1747453,insn,...
M0,q02,ibus_bytes,1214336,byte,...
M0,q02,dbus_bytes,457124,byte,...
M0,q02,digest,324c7cb8...,sha256,...
CAND,q02,session_cycles,<实测>,cycles,...
CAND,q02,delta_vs_M0,<封存−实测>,cycles,...
```

- `source_path` 必须是**本次运行真实产生的文件**，不得填封存路径（封存值只出现在判定表里）。
- 逐题另存 `console.log` 原样；`run.json` 原样，不改字段。
- 本次协议**不写收据、不动 HTML、不改 INDEX**（profile §5 禁止）。
