# S6-B · 冻结/收尾自检

生成: 2026-11-23T20:29+08:00

## 1. 进程

| 项 | 值 |
|---|---|
| pgrep -x -c Vsim（收尾时实测） | 0 |
| 遗留 s4a_build / make | 0 |
| 本包 Vsim 运行总次数 | 0（SC5，配对未启动） |
| no_running_processes | **true** |

## 2. 交付树洁净度

| 项 | 值 |
|---|---|
| S6/ 体积 | 0.25 MiB（上限 20 MiB，余量 99%） |
| S6/B/ 文件数 | 16 |
| S6/B/ 下的 .elf/.bin/.init/.o/.log | **0 个**（构建产物全在 D:/RouteB-work/T11-20261121-S6/b） |
| 构建树是否在交付树内 | 否 |

## 3. 本包文件清单（含 sha256）

| 文件 | 字节 | sha256 |
|---|---:|---|
| bare.csv | 1380 | 7e08b3c3ed2f80b972585548f456cd48f93efe6402212b5870ae4ad093f3e89c |
| build-commands.md | 2703 | 983ca5219c9be6603956c3d03618f9c5bfed1177805eed36bc3f236363e724e8 |
| build-json/build_B0.json | 14154 | 68b42c1352529b91a1c7a572c8f40553d48e65152fdacba9b4e5807acb468458 |
| build-json/build_C0.json | 14081 | faa8e6c37d781fce08db406d7d6a0eceb3492ee2b71bfd7385d3ae2122235eac |
| build-json/build_Cp.json | 14083 | 310e5752a4ac74741d887665b8c6f5361fa360d77b896e62dd02d9cb69c35d65 |
| candidate/manifest.json | 4364 | 394d718953cbc0eef1afa5af343e17d3f3def7a15278511bc51da9ad665208c7 |
| candidate/notes.md | 1666 | fd588f0130f575319dfb0f995dc01647a5b818d448e84ca7cb3ed74b486f9a62 |
| mechanism.md | 2173 | 4d43d2503533a989debdcb6d0fb912d65ece2529629c515bfb74e89126038eec |
| pad-scheme.md | 7707 | 9a06668bd214f8bffcff126ec89f373a89c6b513a0555c74d73ffa0130721d6c |
| pad-source/combo_nano_pad_h92_t40.c | 11325 | 99535f5e60057c38d0031bf71242e976a5a3c4fb151f7c8151507bdd33c27920 |
| pairs.csv | 1604 | 7fe567eb54d1577c5c7ad7954ec6907a03ef03b055c6e7e790c73950be9a8379 |
| per-question.csv | 1202 | 68113aed691c304f3f324ce6b311316795997a3bb62fa8111a3d8ab0cc5daed1 |
| pin.csv | 1701 | ed3e800662949949746719ba54b362554416f91065bef2f408813c715dcc46ea |
| results.json | 5174 | 1e7e4379bb0a3a3ddcd8c1fe815a0f7939aa52f72132326a3bf85818192e92b2 |
| side-effects.md | 2230 | 0e2e1ee084a6ba67c85078b34c6fd3908580cd77c8e5ce78b3532cd480950719 |
| symbols-diff.csv | 17528 | 61cc25385b12f9e20a0d7771a165c9c751a8f95698fae2f97776dbb070784918 |

## 4. 判据回放（一眼可核）

- P1.1 rom_bytes(Cp) = 46,524 → **PASS**
- P1.2 134 个公共 .text 符号实例里 131 个 0/0；不齐的是 mini_native_scalar_expert(−1520/+368)、mini_native_scalar_attention.part.0(+1076)、mini_native_scalar_attention(+1076) → **FAIL**
- P1.3a 0x30d8+368 = 0x3248 ≠ 0x36c8 → **FAIL**；P1.3b 0x350c ≠ 0x398c → **FAIL**；P1.3c 1076−708 = 368 → PASS
- P1.4a 函数首 60 B 是 prologue、nop 实为 0x3114..0x3284 → **FAIL**；P1.4b 0x3248 处是 nop(0x00000013) 而非 addi sp,sp,-112 → **FAIL**
- P1.5 **NOT_RUN**（SC5 在任何 Vsim 之前停止）
- 结论：**PIN_INFEASIBLE**，任务书 §8-1；配对 Δ 未测，任何 Δ 数字都不该出现在本包里。

## 5. 红线自查

- 改 .sv/.v：0；跑 synth/place/route/STA：0；改 T：0（预登记的 1 次 T 调整未使用）；改 tools/*：0。
- 用 S4 console / 12 题表当本包数据：0（本包 0 次运行，per-question.csv 全 n/a）。
- 把裸建对裸建的差当 Δ：没有（C0/B0 的 528 B 尺寸差只作身份核对与诊断，未转成 pp）。
