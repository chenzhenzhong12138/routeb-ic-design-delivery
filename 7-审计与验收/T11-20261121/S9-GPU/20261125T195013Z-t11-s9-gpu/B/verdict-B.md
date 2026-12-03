# verdict-B · S9G-B「路由与专家共用一次量化」一刀

> 只判留/弃，不出 PASS/FAIL。依据 profile §5 B 包判据 + 任务书 §5.1 的两处口径修正（噪声 R 用重跑父版取；三指标由探针件承担）。

## 1. 三项判据逐条

| 判据 | 要求 | q02 | q06 | 结论 |
|---|---|---|---|---|
| tokens_equal | 两题 port1 vs port 的 `STUDENT_NATIVE_TOKEN`（token + 16 hidden + 256 logits）逐字节 | true（4/4 步，diff 空） | true（11/11 步，diff 空） | 满足 |
| cycles/instrs 同向下降 | 两题都降 | cycles −1.7348% / instrs −1.5314% | cycles −1.0163% / instrs −0.8323% | 满足 |
| dcyc_pct > 噪声 R | R=0 → 门槛 ≥0.10%（严格下降） | 1.7348% > 0.10% | 1.0163% > 0.10% | 满足 |

阈值口径：profile §9 变更 7 已裁决 —— 2% 档只适用于移植（A 包已兑现 −5.1126% / −4.6213%），一刀按 §5 `B-S2`「两题同向下降 + 降幅 > 噪声 R」判，不设 2% 门槛。

**噪声 R = 0**：父版 `port_q02` 同一二进制重跑（`B/runs/noise_port_q02`）与 `A/runs/port_q02` 的 cycles=5096153、instrs=517419 完全相同，token 行逐字节一致（见 `noise.txt`）。判据因此退化为「严格下降 + ≥0.10%」。

## 2. 裁决

**保留补丁**（进下一轮认证前的注意项见 §4）。

- 整会话收益（只用无插桩件；探针件数字不入账）：
  - q02：5,096,153 → 5,007,746 cycles（−88,407，−1.7348%）；517,419 → 509,495 instrs（−7,924，−1.5314%）
  - q06：17,630,449 → 17,451,278 cycles（−179,171，−1.0163%）；1,778,038 → 1,763,240 instrs（−14,798，−0.8323%）
- 段级归因（探针件，只作定位）：改动只落在 expert 段 —— q02 2,420,563 → 2,334,382（−86,181，该段 −3.561%）；q06 7,232,731 → 7,128,172（−104,559，该段 −1.446%）。attn/lm/proj_q 的变化在 ±1,400 以内（q06 lm +179、proj_q 0），属插桩与代码布局噪声。
- 机理：`MINI_ROUTER` 打分原先经 `matmul()` 内部对 `normalized[row]` 再 `quantize` 一次（16 次取峰 + 16 次定点除），与 expert 前的 `quantize(normalized[row],16,activation)` 重复；改为先量化、再用 `matmul_q()` 复用同一份 int8 activation 与 scale 打分。整数累加顺序与 `rounded((float)acc*s)` 未变，故逐位一致。

## 3. 三指标（S1 证据）

TTFT = step_cycles[0]；session = step_cycles[-1]；decode = (session − TTFT)/(steps − 1) 向下取整。

| q | arm | TTFT | decode | session | steps |
|---|---|---|---|---|---|
| q02 | port_attr（attr2_q02） | 2,332,573 | 882,822 | 4,981,040 | 4 |
| q02 | port1_attr（attr2p_q02） | 2,283,179 | 870,016 | 4,893,229 | 4 |
| q06 | port_attr（attr2_q06） | 6,171,937 | 1,128,603 | 17,457,970 | 11 |
| q06 | port1_attr（attr2p_q06） | 6,117,972 | 1,123,525 | 17,353,231 | 11 |

三指标是**插桩件**口径（含 csrr 开销），不能与无插桩件的整会话 cycles 直接相减；两者差见 `probe-perturb.txt`（−0.3736% ~ +0.0505%，符号不定），说明插桩开销与代码布局效应同量级。

## 4. 进下一轮认证前的注意项

1. touched_files 比任务书原定的四份多两份：`attr2p_q02.cu`、`attr2p_q06.cu`。原因是 profile §9 变更 3 与任务书 §4.2 要求 `arm = port1_attr` 必须有探针件，否则三指标只有父版一侧。这是同一次插桩手法在候选件上的复用，不是第二种改动。
2. `gpu/logs/build-summary-b.jsonl` 为 0 字节：A 的 `gpubuild-s9.sh` 内联 Python 只传 4 个参数却读 `sys.argv[5]`（IndexError），A 包同一处也是 0 字节（profile §9 变更 4 的已知瑕疵）。本次构建的 rc/bytes/SHA 取自脚本 stdout 的 BUILD 行并落 `build.csv`；没有改脚本参数，以免与 A 的 CUCC 口径产生差异。
3. 插桩未做「四段之和 = 整会话」的强等式。如实口径（数字与残差均未改动）：
   - q02：4,974,489 / 5,087,490 = **97.779%**，**低于 98% 口径 0.221pp**，残差 113,001 cycles；
   - q06：17,440,468 / 17,564,586 = **99.293%**，**达标**，残差 124,118 cycles；
   - 结论：**q02 略低于口径、q06 达标**；两题残差分别占各自 PERF 的 2.221% / 0.707%（均 <2.3%），与 T10 的 1.1–1.7% 同量级。B-S3 只要求四段占比齐全，故不影响 B-S3 的判定。
4. 逐位一致性覆盖 4 + 11 步的 token + 16 hidden + 256 logits 整行；hidden 为每步最后一个 token 的 final_hidden，中间步不会打印（与 A 包同一口径）。
