# T11-S7-followup · 交接（三段）

    状态: A=READY（PASS），B=NO_GO(measurement)（PASS 复核），C=NOT_RUN
    时间: 2026-11-24 15:10 → 16:58（108 min / 6 h）
    交付影响: 零新候选、零正式版本变更、零旧证据改动；新增本轮实验目录 + run 记录

## 已确认（可当硬事实引用）

1. **环境已打通**：WSL Ubuntu-24.04 + riscv64-unknown-elf-gcc 13.2.0 可用；S7 的 Wsl/E_ACCESSDENIED **未复现**；
   原 S7 的两条闸门（交付树外不可写、WSL 拒启）在本会话（danger-full-access）下都不存在。证据：A/preflight.md。
2. **四版可复现**：C0 45,996 / Q0 46,196 / A0 46,132 / M0 46,332 B；编译源 SHA 与声明源逐字节一致（4/4）；
   q02 四次 digest 全 == 324c7cb8…；输出非空（hidden 64 / logits 1024）。证据：A/builds.csv、A/smoke.csv。
3. **钉住件与 S4 逐字节相同**：C0p = 5976ad61…（= S4 C-norm）、A0p = 6577c9d3…（= S4 A-norm）；
   tester 独立重建 C0p 得同一 SHA（三方一致）⇒ 工具链与填充配方 == S4。证据：B/pin.csv、B/verify/report.md。
4. **P2 受控结果可复现 S4**：q02 3,980,419 vs 3,800,443（2.5050 pp / 4.5215 %）、q06 14,235,128 vs 13,697,787（7.4791 pp / 3.7748 %）；
   134 个公共符号 addr/size 差全 0。证据：B/per-question.csv。
5. **三个候选对不可测**：Q0/M0 使 matmul 与 mini_native_scalar_expert 次序互换（位移含负值），nop 只能后移 ⇒ REORDER_INFEASIBLE。
   证据：B/pin.csv、B/symdiff-*.csv。
6. **机制存在但收益不可推**：Δinstr P1 −13.18 / P3 −13.67 / P4 −9.99 %（q02），可加性残差 −0.56/−0.41 %（≤1 %）。
   证据：B/alt-control.md（一次，判据事前冻结）。

## 给下一轮的输入

1. **交付件仍 V5**，S4 四口径不变：交付绝对 7.2762 % / 受控增量 4.5952 pp / 累计 9.1187 pp / 12 题取低 9.1012 pp / 方法不确定度 ≥0.58 pp。
2. **不要重算本轮口径**：X0=7,184,546、p(q)/r(q) 换算、D=max(drift,0.58)、三态判据 —— 都在 run/profile.md，可直接复用。
3. **可直接复用的工具**（在 D:/RouteB-work/T11-S7-followup-20261124T071008Z-t11-s7-followup/tools/）：
   build4b.py（B 修好的构建入口，pad 分支可用，产出的钉住件与 S4 相同）、rom12.py（逐题 ROM，参数化）、run1.py（单实例串行 + PID 自管）。
   ⚠️ A 的 build4.py 的 pad 分支有转义 bug（裸建不走该分支所以没暴露）；B 新建了 build4b.py 并证 SHA 与 S4 相同。
4. **两个坑**：S4 归档的 runs 是**钉住件**不是裸建（别拿裸建对 S4 的数字）；git 默认 autocrlf 会让 patch 写出 CRLF 造成假失败。

## 仍未解

1. **「叠加是否优于 V5」仍未回答** —— 本轮是测量条件不足（REORDER），不是被证伪。要回答必须换方法（S6 已列三条路径），
   且必须先重测布局噪声底（S1 的 σ_core 5.75 pp 仍是本平台最硬的障碍）。
2. **钉住件本身有代价**：C0→C0p 多 908 条 nop 却 +251,282 cycles、ibus +30.98 % ⇒ p(q) 只对「该布局 + 该填充量」成立，
   不是无填充水位上的收益。任何引用 4.9921 pp 的地方都要带这句。
3. **12 题未跑**（C=NOT_RUN），GPU 两题本轮不在范围内。
4. **S6 遗留三议题**未动：down 段 2,839 条未定位指令、ibus 反常、0.58 pp 未归因。
