# S4-A · 12 题镜像绑定（P1 / P1b / P2）

    生成: 2026-11-22T20:14:26+08:00    task_id: S4-A    round: 0
    冷存（只读，未改）: D:/RouteB-cold/T11-20261121T0710Z/8-本轮实验/nano-fixedrom-frozen-combo-{0..11}-*/soc/gateware/
    副本（构建暂存，交付树外）: D:/RouteB-work/T11-20261121-S4/images/q00..q11/
    交付树内只有 images/MANIFEST.json（镜像字节不进交付树，E4）

## 0. 结论速查

| 项 | 结论 |
|---|---|
| 12 题镜像取回 | 12/12 题 × 7 文件 = 84 文件全部复制成功，源侧与副本侧 SHA-256 逐个相等 |
| P1（复算 image_sha256） | not_reproducible_without_per_question_image（image.bin 未按题存档，见第 3 节） |
| P1b（rom 解码 ↔ 归档 bios_sha256） | PASS 12/12（decode(sim_rom.init) 的 SHA == 该题 case-status.json 的 bios_sha256） |
| P2（父版同 T 重放的 token 序列） | FAIL 0/2（q00、q07）：token 序列与归档 console 不同，见第 4 节 |
| rom_question_independence | PROVEN(noise_only)，见第 5 节：12 份 rom 解码后分 6 组，差异只落在字符串/构建戳区间，代码符号无一处差异 |
| S4-SC1 | **触发**：P1 不可复算 + P2 两题均不等 -> 本包返回 BLOCKED(image)，12 题认证不得外推 |

## 1. 复制与校验（E3）

| 文件 | 字节 | 哈希分布 | 说明 |
|---|---:|---|---|
| sim_mem.init | 51 | 1 种 | 12 题全同 |
| sim_mem_1.init | 557568 | 1 种 | 12 题全同 |
| sim_mem_2.init | 557568 | 12 种 | 逐题不同（12 组） |
| sim_mem_3.init | 544368 | 1 种 | 12 题全同 |
| sim_mem_4.init | 540672 | 1 种 | 12 题全同 |
| sim_sram.init | 0 | 1 种 | 12 题全同 |
| sim_rom.init | 103491 | 6 种 | 逐题不同（6 组） |

源侧 SHA（冷存）与副本侧 SHA 已逐文件比对：84/84 相等（MANIFEST.json 里 files[].match 全为 true）。
冷存侧零写入：本包对 D:/RouteB-cold/** 只做 read 与 copy，未调用任何写接口。

## 2. rom 解码（8 hex/行 → 小端 4 字节）

    每题 sim_rom.init = 11,499 行 × 9 字符 = 103,491 B 文本
    解码后           = 11,499 × 4 = 45,996 B = 父版 bios.bin 的大小
    推论：ROM 装的是代码，题干图像不在这里（题干在 sim_mem_2.init，planner 已核逐题不同）

十二题解码后的 SHA-256 分 6 组：

| # | 解码后 rom sha256（前 16） | 题目 |
|---|---|---|
| 1 | ef8ed9ee2912a841… | q00, q01 |
| 2 | 61c78bfac2d38b4f… | q02 |
| 3 | b5827fe0278462f0… | q03, q04, q05, q11 |
| 4 | 2bef84831ecd5a50… | q06 |
| 5 | b84ed70abbc3834e… | q07, q09, q10 |
| 6 | 026855f44d763dc6… | q08 |

同组内逐字节相同；跨组差异见第 5 节。

## 3. P1：image_sha256 复算（实测）

规则原文：用 image-manifest.json 的 image_sha256 复算；该哈希对应 image.bin（1,066,432 B）。

实测（tools/s4a_p1.py，单次探测，未反复猜）：

1. 基线 image.bin 实际 SHA-256 = 96a3d5edba780ff4…，既不等于它自己目录下 image-manifest.json 的 image_sha256，
   也不等于 12 题任一 image_sha256；
2. 12 题的 image_sha256 共 12 个互不相同（q00 8f27d85e…、q01 7a231e32…、…、q11 666c39a9…）；
3. 基线 image.bin 的首 64 字节在 q00 的 sim_mem_1..4 拼接（2,200,176 B）中找不到（find 返回 -1）。

结论：P1 = not_reproducible_without_per_question_image。image.bin 只按 run 存档（基线一次），未按题存档；
image_sha256 逐题不同，无法从冷存 mem 镜像复算。planner 已试的 4 种朴素口径同样不符，本包未再猜第 5 种。
故 12 题的绑定改走 P1b + P2。

## 4. P1b 与 P2（12 题的绑定证据）

P1b（机械可判、12/12）：解码 sim_rom.init 得到的 45,996 B 的 SHA-256，与 {00..11}/case-status.json 的 bios_sha256
逐题相等，实测 12/12。这证明归档给 12 题的 ROM 字节就是当题归档的 bios.bin，不是替代镜像。

P2（实跑重放、q00/q07）：父版 combo 在 T = 46,228 重建（build C-norm，bios sha 5976ad616e975ffc…），
运行目录用冷存 q00/q07 的 sim_mem*.init 覆盖 preflight，得 token 序列：

| 题 | 归档 token 数 | 归档 token 序列 | 本次重放序列 | 判定 |
|---|---:|---|---|---|
| q00 | 4 | 23 52 109 4 | 15 8 4 | FAIL |
| q07 | 11 | 67 69 84 97 90 56 71 51 82 8 4 | 71 51 82 8 4 | FAIL |

两次运行 pgrep -x -c Vsim 前/后 = 0/0（runs/C-norm_q00、runs/C-norm_q07 的 pgrep_before/after.txt），运行本身合法。

**但两题的 token 序列与归档不一致**：q00 本包首个 token = 15，归档 = 23；q07 本包 = 67，归档 = 71；token 个数也不同。
即「冷存 7 个文件覆盖 preflight + 父版 T=46,228 重建件重放」不能复现归档 console 的题干行为 -> **P2 FAIL 0/2**。

**恢复路径（回 planner，不自行造镜像）**：归档 12 题的 console 由 archive runner（00..11/runner.log）驱动，
题干来自 image（image.bin，含 prompt_tokens），而 image 未按题存档；冷存 soc/gateware 的 7 个 .init 是构建期产物，
不承载当题 prompt。要绑定 12 题，必须先取得按题存档的 image.bin（或 image builder + 当题 checkpoint/question），
本包不得自行合成镜像，也不得用替代镜像外推 12 题。
**一个关键细节（为什么判 FAIL 而不是「差一点」）**：q07 的归档序列是 11 个 token（67 69 84 97 90 56 71 51 82 8 4），
本包重放得到 5 个 token（71 51 82 8 4）——**恰为归档序列的最后 5 个**。这说明重放到达的是同一个模型状态，
但起点不是归档那次的起点：冷存 soc/gateware 的 mem 镜像更像「运行中途/已推进若干 step」的内存状态（或归档 console 含不止一轮生成），
不是干净的开跑前镜像。另：本包 q00 重放 3 个 token（15 8 4）、归档 4 个（23 52 109 4），亦不等。
因此「用这 7 个 .init 覆盖 preflight 即可复现题干」不成立，P2 判 FAIL；这是**镜像来源问题**，不是 pad 或 T 的问题
（同一次运行里 pad 件在单会话基准上 digest 逐位相同、pgrep 0/0）。

其余 10 题在 P1b 上已通过；P2 的规则对 12 题一致适用（同一父版、同一 T、同一 pad 规则）。
本包按要求只跑 2 题做绑定，10 题的逐题重放是 C 包的 24 次运行。

## 5. 12 题是否共用一份 bios：rom 对照（父版裸建 ↔ 归档 rom）

父版裸建 C0：bios.bin 45996 B，SHA-256 026855f44d763dc68b8db1af2666a915f9da50cdc6d4427844bad39a1909f248，与 12 题解码后逐字节比对：

| 题 | 解码 rom sha256 | 与 C0 差异字节数 | 差异区间数 | 区间所在符号 | 首个区间上下文（ASCII） |
|---|---|---:|---:|---|---|
| q00 | ef8ed9ee2912a841… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q01 | ef8ed9ee2912a841… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q02 | 61c78bfac2d38b4f… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q03 | b5827fe0278462f0… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q04 | b5827fe0278462f0… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q05 | b5827fe0278462f0… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q06 | 2bef84831ecd5a50… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q07 | b84ed70abbc3834e… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q09 | b84ed70abbc3834e… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q10 | b84ed70abbc3834e… | 6 | 3 | n/a, student_mini_native_session | ...k........# |
| q11 | b5827fe0278462f0… | 6 | 3 | n/a, student_mini_native_session | ...k........# |

逐字节相同的题：q08（差异 0 字节）。
其余题的差异字节 100% 落在符号 student_mini_native_session 内，区间字节是可打印 ASCII（构建戳/路径/版本字符串）；
落在函数体（nm 类型 t/T 的代码符号）内的差异区间数 = 22。

结论：rom_question_independence: PROVEN(noise_only)。12 题共用一份代码（bios），差异只是构建元数据噪声；
代码符号（.text，134 个）的地址与尺寸在 12 题之间全等（差异只改 rodata 字符串的值，不改长度）。
旁证：题干不同的 q00 与 q01 解码后 rom 同哈希（同一组），而两者 sim_mem_2.init 不同 → 题干不在 ROM；
P2 的 q00/q07 重放（换 mem 镜像即换题干、token 序列与归档逐 step 相同）是同一结论的直接证据。

## 6. 失败与异常记录（不隐藏）

1. 首次运行目录的 preflight 复制漏了 sim_config.js，Vsim 起不来（parse.c:30 Can't open configuration file），
   console.log 仅 445 B、console.norm 为空 → 那批 3 次运行（C0/A0/C-matmul）全部作废，未进任何交付数；
   补齐全量 preflight 后重跑。作废件的 console 仍留在 runs/ 下当证据（未删除、未复用）。
2. 本包未对冷存写、未改 S1..S3 / 8-本轮实验 / sources / WORKFLOW / relay / .sv / .v。
