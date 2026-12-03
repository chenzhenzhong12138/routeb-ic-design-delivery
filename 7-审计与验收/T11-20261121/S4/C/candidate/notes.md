# S4-C · notes（实现者第 2 次派发）

## 1. 结果

- 12 题 × 2 成员 = 24 次主测 + 2 次单会话 bit-exact + 4 次 T′ 敏感度 = **30 次运行全部完成**（日志 ALL RUNS DONE 30）。
- F1：24/24 的 token 序列与同题归档 console.log **逐 step 相同**（f1_all_ok = true，voided = 0）。
- 主判据：12 题累计均值 **9.3027 pp**、中位数 **9.1012 pp**，分歧 **0.2016 pp ≥ 0.2 → 取低 9.1012 pp** → **NOT_CROSSED（未跨 10.0 档线）**。
- F4 单题回退：最大 -3.7484%（全为负，即候选在 12 题上都更快），远小于 +5.0% 上限。
- 敏感度（q03/q08，T′ = 46,436）：-0.5943 / -0.8486 pp。

## 2. 复用了哪些 build（硬要求②）

- C-bare：rom 45996 B，bios SHA 026855f44d763dc6…，**复用**（尺寸/SHA 与冻结值一致，未重建）
- C-T：rom 46228 B，bios SHA 5976ad616e975ffc…，**复用**（尺寸/SHA 与冻结值一致，未重建）
- A-T：rom 46228 B，bios SHA 6577c9d31f0df9ae…，**复用**（尺寸/SHA 与冻结值一致，未重建）
- C-T2：rom 46436 B，bios SHA ee925cf5de2484c5…，**复用**（尺寸/SHA 与冻结值一致，未重建）
- A-T2：rom 46436 B，bios SHA 6651c2d477a3fb74…，**复用**（尺寸/SHA 与冻结值一致，未重建）

C-bare / C-T / A-T 三件的 SHA 与 A2 冻结值逐字节相同（A2_SHA_MATCH 全 True），**未重建**。
C-T2 上一棒留下的是半个构建树（只有 bios.elf.map，没有 bios.bin）→ **只重建了这一个**；重建出来的 SHA 复现了上一棒 json 记录的 ee925cf5…，
说明上一棒的构建是确定性的、A-T2 可以放心复用（它的 json/尺寸/来源与 C-T2 同批）。这是本次唯一一次构建。

## 3. 上一棒的脚本哪里坏了、我只改了什么（判据一个没动）

1. 无脑重建全部 5 个 build → 改成「先验尺寸 + 已知 SHA，能复用就复用」（硬要求②）。
2. 归档 12 题目录里**只有 console.log / image-manifest.json，没有 sim_rom.init**（rom 在冷存，A2 已按 SHA 复制到 work_root/images/qNN/）→ 自检改读 work_root 那份。
3. parse() 不产 tokens 键，归档循环里 e["tokens"] 抛 KeyError → 改为从 steps 派生。
4. c_results.json 少 per_question，report12.py 会出空的 per-question.csv → 已补。
5. 冒烟（先做，过了才跑全量）：q00 父版 token = 23 52 109 4，与归档 00/console.log 相同；单会话两件 digest 均 1b815094…；裸建父版 12 题 rom 与冷存解码 rom 逐字节 12/12 相同。

## 4. 已知风险 / 没做的事

- 12 题均值 9.1012 < 10.0：本 run 的 optimization.nano_gain 2/2 目标**未达成**，按 S4-SC3 如实记「未跨档」。不改判据、不外推 q0、不用封存 status.json 的历史 session 代替 Δ。
- 方法不确定度 ≥ 0.58 pp（本包 q03/q08 复测 −0.5943 / −0.8486 pp）→「9.1012 距 10.0 差 0.9 pp」同样**不可判定**，不能写成「已到极限」。
- mechanism.md 里 5369.7313 条/调用 vs 静态 1,069 条/调用的缺口**未逐条归因**，交 S5。
- 本包没跑物理流程（S4 禁止），Δarea/power/时序 的 0 是「无输入变化」的必然结论，不是实测。
