# 12 题原始证据索引（外部证据，不随包拷贝）

原始证据在封存目录（**只读**）：
`D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付\7-审计与验收\T11-20261121\S7-artifact12\20261124T095634Z-t11-s7-artifact12\A\runs\<A0|M0>\<q>\`

每题每成员一个目录，内含 `run.json`（PID/时间/digest/cycles）、`console.log`（原始串口输出）、
`console.raw`、`console.norm`、`console.norm.digest`、`sim_rom.init`、`vsim.pid`、`pgrep_before.txt`、`pgrep_after.txt`。

**为什么不全拷进来**：24 个运行目录各含一份 11.8 MB 仿真器副本，整拷会破坏"最小包"约束（spec §2/§4）。
本索引给出每个 `console.norm.digest` 的 SHA256，任何人拿封存目录即可逐条核对；
本包已把**结果数值**副本放进 `results/`，两者应逐值一致。

## 1. 逐题索引表（24 条）

`digest` 列是归一化输出摘要（A0 与 M0 同题**相同**，即 `out_identical=True`）；
`norm.digest_SHA256` 列是该 `console.norm.digest` 文件本身的 SHA256（可核性锚点）；
`wall_s` 是该次运行墙钟秒数。

| 题 | 成员 | cycles | digest | norm.digest_SHA256 | wall_s |
|---|---|---:|---|---|---:|
| q00 | A0 | 4549606 | b32cfaa817060a9f… | a7581fc3b3b199d9… | 15.7 |
| q00 | M0 | 4019696 | b32cfaa817060a9f… | a7581fc3b3b199d9… | 15.7 |
| q01 | A0 | 4539069 | faf7a43557be8fc0… | d96d6935c0893983… | 15.7 |
| q01 | M0 | 4012519 | faf7a43557be8fc0… | d96d6935c0893983… | 14.7 |
| q02 | A0 | 3667981 | 324c7cb8d628421f… | 31d3ca47e889f994… | 15.8 |
| q02 | M0 | 3260783 | 324c7cb8d628421f… | 31d3ca47e889f994… | 14.7 |
| q03 | A0 | 7331556 | bb19729f2e93869f… | 1ef785dcbf180f26… | 23.7 |
| q03 | M0 | 6577412 | bb19729f2e93869f… | 1ef785dcbf180f26… | 22.7 |
| q04 | A0 | 7330218 | 1c1f52e5f0fc6bed… | 9bcb061bb4b52163… | 23.7 |
| q04 | M0 | 6573226 | 1c1f52e5f0fc6bed… | 9bcb061bb4b52163… | 23.7 |
| q05 | A0 | 7331046 | 0ca6d6f091244c4e… | 40dd6888a2bcdfda… | 23.7 |
| q05 | M0 | 6575065 | 0ca6d6f091244c4e… | 40dd6888a2bcdfda… | 22.7 |
| q06 | A0 | 13142249 | 88953f841b504d47… | ec6f404db9154ff7… | 36.8 |
| q06 | M0 | 11951180 | 88953f841b504d47… | ec6f404db9154ff7… | 34.9 |
| q07 | A0 | 12538926 | d9c3b34efe828ba5… | f4cff98961525eb6… | 35.7 |
| q07 | M0 | 11406346 | d9c3b34efe828ba5… | f4cff98961525eb6… | 34.7 |
| q08 | A0 | 11945185 | 57d5ba63ff45789e… | 799c044773404516… | 36.7 |
| q08 | M0 | 10868518 | 57d5ba63ff45789e… | 799c044773404516… | 34.7 |
| q09 | A0 | 7126919 | c66bd521e1df0224… | bef46fea74b989b5… | 19.7 |
| q09 | M0 | 6306442 | c66bd521e1df0224… | bef46fea74b989b5… | 19.7 |
| q10 | A0 | 7117768 | 80caa89102eb76f0… | ddac34168a55021e… | 19.7 |
| q10 | M0 | 6299830 | 80caa89102eb76f0… | ddac34168a55021e… | 18.7 |
| q11 | A0 | 5735256 | c6bc4e13ea0eb5d2… | 0b9f7af7d073bd94… | 18.7 |
| q11 | M0 | 5089604 | c6bc4e13ea0eb5d2… | 0b9f7af7d073bd94… | 17.7 |

说明：上表 `cycles` 取自各目录 `run.json` 的 `cpu.cycles`（绝对累计值）。
q09 的判定行：A0 = 7,126,919 / M0 = 6,306,442，digest = `c66bd521…318e`。

## 2. 逐题输出一致性（与 `results/per-question.csv` 对齐）

`out_identical=`True 的判据是"同题 A0 与 M0 归一化 digest 相等"，12 题全为 True。
若复现者在自己机器上得到不同 digest，**先查身份**（`bin/Vsim`、`bin/<bid>/bios.bin`、重生 ROM 的 `init_sha256`），
身份不符则该次运行作废，不得改判判据。

## 3. 本轮新增的一次证据（包自入口复现）

q09 由本包 `tools/` 在全新目录 `D:\RouteB-work\T11-M0-certification-20261124T143319Z-t11-m0-certify\repro\q09\` 重跑得到，
与上表 q09 行逐位一致。命令、PID、`pgrep` 前后与读取路径见 `repro/log.md`。
