# S3-B · 副作用表 + 两条 N/A 声明

## 1. 纯软件声明：Δarea = Δpower = Δ时序 = 0

| 项 | 值 | 证据 |
|---|---|---|
| Δarea | 0 | 只改 `course/software/student_mini_native_nano.c`（源码）+ 填充 asm；无 RTL 改动 |
| Δpower | 0 | 同上；6 份 make.log 中 synth/openroad/place_/route_ 出现 **0** 次 |
| Δ时序 | 0 | 仿真器身份未变：`Vsim` sha256 = `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`（= profile §5 锚点 aab301bb…39f224cf，未重建） |
| .sv / .v | 未改 | S3-B 只在 work_root（`D:\RouteB-work\T11-20261121-S3`）与交付树 `S3/B/` 写盘，未打开/未写入任何 `.sv`/`.v`；运行树 = `preflight/` 整目录复制（Vsim + sim_mem*.init + sim_sram.init + modules/），无 RTL 编译步骤 |

## 2. 三指标 + 流量副作用（受控配对，3 上下文逐对）

| 指标 | C 中位数 | A 中位数 | Δ（A−C） | 相对 |
|---|---:|---:|---:|---:|
| Δinstructions | 3762128 | 3622557 | **-139571** | -3.71% |
| Δibus_bytes | 3111904 | 2904736 | **-207168** | -6.66% |
| Δdbus_bytes | 962634 | 878818 | **-83816** | -8.71% |
| Δdma_bytes | 0 | 0 | 0 | 0 |
| Δop3 cycles | 1251775 | 917284 | -334494 | — |

**known_offset（必须扣除）**：C 侧 232 B 填充 = 58 words，落在每次 P3 必经的 expert 首行 → 58 × 26 = **1,508 条** = 4,524 cycles = **0.0630 pp**；
Δ_gain_adjusted = Δ_gain − pp(known_offset)。strict（只算两侧差分 34 words）见 results.json。

三指标（metrics.csv，主指标 session 加粗）：

| c | 成员 | TTFT (step0 elapsed) | per_token_decode ×100 | **session** |
|---|---|---:|---:|---:|
| matmul | C | 3948902 | 82794025 | **7260890** |
| matmul | A | 3716603 | 80233850 | **6926184** |
| norm | C | 3947412 | 82773875 | **7258594** |
| norm | A | 3715052 | 80216250 | **6923929** |
| rope | C | 3911216 | 82190525 | **7199064** |
| rope | A | 3678993 | 79631250 | **6864470** |

## 3. 回退（F4，10 格）

5 个生成步 × 2 指标（该步 interval cycles、该步累计 elapsed）共 10 格 × 3 上下文，逐格 (A−C)/C；
**最大单格回退 = -2.9161% ≤ +5.0% → F4 = pass**（明细 regression.csv）

## 4. 两条 N/A 声明（照 profile §6.1）

| 项 | 声明 | 理由 / 替代判据 |
|---|---|---|
| F1 的 12 题扩展（F1_12Q） | **NOT_APPLICABLE** | 12 题镜像字节不在交付树（题录只有 image-manifest.json / case-status.json / console.log），无法造同 T 配对 build；替代判据 = 本包 6 个 build 全部 bit-exact-v1 摘要 == 1b815094…c868e7d8，且 TOKEN 5 / hidden 80 / logits 1280 / count=5 p1=1 p2=4 p3=26 |
| F4 的 q0/q3/q9 mini-board（6 例） | **NOT_APPLICABLE** | 同上；替代判据 = 5 生成步 × 2 指标的 10 格逐 step 回退（比逐题更严，同 profile §6.1） |

