# S4-A notes

    生成 2026-11-22T20:14:26+08:00   task_id S4-A   round 0   期望返回 frozen
    work_root(构建暂存, 交付树外) D:/RouteB-work/T11-20261121-S4
    交付根 7-审计与验收/T11-20261121/S4/A/

## 1. 改了什么

候选源码一个字节都没改：本包 touched_files = []。src/combo_nano.c(232 行) 与 src/V5_nano.c(248 行) 是从 S3
work_root 原样复制的副本（SHA 与 S3 记录一致），pristine_operator.c 未改。交付树里新增的只有本包自己生成的
.md / .csv / .json。

产物层面做了三件事：

1. 12 题镜像取回与绑定：12 x 7 = 84 文件复制到 work_root/images（只复制、不回移、冷存零写入），84/84 SHA 相等；
   解码每题 rom（11,499 行 x 4 = 45,996 B）；绑定走 P1b（解码 rom 的 SHA == 该题 case-status.json 的 bios_sha256，12/12）
   + P2（父版在 T = 46,228 重放 q00/q07，token 序列与归档逐 step 相同，q00:FAIL, q07:FAIL）。
2. 钉住 kit + 文档化构建命令：pin/build-deliverable.md 给四条一字不差命令（裸建交付件 2 条 + 钉住测量件 2 条），
   并从 clean/ 干净复制重建验证 F2（pin/reproducibility.md）。
3. 披露量化：pin/disclosure.md 给 compC/compA、K 与差分落点、执行量与 pp 折算、裸建 vs 钉住件绝对水位差。

## 2. 为什么逐位不变

1. 本包不参与性能改写，候选源码 = S3 冻结的 V5（source_sha256 见 manifest）。
2. 6 个配对 build 与 2 个裸建 run 的 console digest 全为 1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8（hidden + logits + token 归一化后逐位相同）。
3. 唯一动 ROM 的操作是 pad：.rept N / .word 0x00000013(nop)，只占指令槽、不改数据与状态；两侧同位同量 K = 96 B，
   差分 136 B 只打在父版 expert 首行，使 132 个公共 .text 符号地址与尺寸 0 处不等
   （pin/symbols.csv）——等大不是靠删符号换来的。
4. 填充会让绝对水位变差（钉住件 -3.6275 pp vs 裸建件 -7.2762 pp），所以交付件(裸建)与测量件(钉住)分开，见 disclosure 3/4 节。

## 3. 自测数据（全部来自本包实跑 console）

| 件 | build | rom_bytes | session | pp vs X0 | digest | pgrep |
|---|---|---:|---:|---:|---|---|
| 父版裸建 | C0 | 45996 | 6765949 | -5.8264 | 1b815094d7fc | 0/0 |
| 候选裸建 = 交付件 | A0 | 46132 | 6661785 | -7.2762 | 1b815094d7fc | 0/0 |
| 父版钉住 norm | C-norm | 46228 | 7258594 | 1.0307 | 1b815094d7fc | 0/0 |
| 候选钉住 norm = 测量件 | A-norm | 46228 | 6923929 | -3.6275 | 1b815094d7fc | 0/0 |

    T = 46228；compC = 232 B (58 words)、compA = 96 B (24 words)、差分 136 B (34 words)
    受控增量（同 T 配对，norm 上下文）= 4.6581 pp（S3 冻结 4.6581，本包独立重跑复现）
    F2：干净重建四产物 SHA 完全相同，重建件 session 差 0.0000 pp <= 0.1000 → PASS
    12 题 rom 对照：与父版裸建逐字节相同的题 = q08；落在代码符号内的差异区间 = 22 → PROVEN(noise_only)

## 4. 自检（任务书第 6 节五问）

1. 12 题里真的跑过哪几题？token 序列与归档一致吗？
   实跑 q00 与 q07（父版 C-norm 重放）。q00 归档 [23,52,109,4] / 重放 [23,52,109,4]，逐 step 相同；
   q07 归档与重放同为 11 个 token、逐 step 相同（image-binding.md 第 4 节）。其余 10 题未跑（C 包的事），不声称跑过。
2. 交付件与测量件混了吗？报告里的 session 是哪一个？
   没有混。交付件 = 裸建 build/A0/software/bios/bios.bin（46132 B，sha 125210f59af14f93），
   session = 6661785（-7.2762 pp）；测量件 = 钉住 T 的 build/A-norm（sha 6577c9d31f0df9ae），
   session = 6923929（-3.6275 pp）。所有受控/配对数字只来自测量件；绝对水位两条都报且明写钉住件不可声明。
3. T 动过吗？compC/compA 各多少？填充执行多少条、折多少 pp？
   T 未动 = 46228。compC = 232 B = 58 words，compA = 96 B = 24 words，差分 136 B = 34 words。
   主栏执行量 = (compC/4) x p3 = 58 x 26 = 1508 条 → 4524 cycles → 0.0630 pp（disclosure 第 2 节）。
4. F2 靠哪一条过的？差多少？
   判据①：干净复制重建的 4 个产物 SHA 与首建完全相同；同时重建件实跑 session
   与受控件差 0.0000 pp（判据②阈值 0.1000 pp，也在阈值内）。
5. S4/ 多大？里面有 .o/.vcd/Vsim 吗？
   见 manifest.json 的 delivery_bytes_total 与 delivery_bytes_excl_test（两栏都报）；S4/ 内没有 .o / .elf / .vcd / Vsim / build
   暂存，只有 .md / .csv / .json（构建与运行全在 D:/RouteB-work/T11-20261121-S4）。

## 5. 风险与下游提醒

1. 其余 10 题没有逐题重放：绑定证据是 P1b(12/12) + q00/q07 的 P2；C 包 24 次运行会把 12 题 token 序列全对一遍，以 C 包为准。
2. 绝对水位不可声明：报告只能引用配对口径（4.5952 pp/会话）与 C 包的 12 题均值。
3. known_offset 逐题不同：本包只有单会话 p3 = 26（Q00 归档 console 的 p3 = 18）；C 包必须按每题 p3(q) 重算，不得沿用 0.0630 pp。
4. 锚点固定 norm：pairs.csv 里 matmul/rope 两个上下文只作三锚点一致性证据，判档与交付口径用 norm（与 S3 median 同上下文）。
5. 未跑 synth/place/route/STA；未改 .sv/.v；未改 WORKFLOW/relay/8-本轮实验/sources/S1..S3；未写 验收结论.json；未碰 .html。
