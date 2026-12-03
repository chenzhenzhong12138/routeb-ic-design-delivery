# B/candidate/notes.md · 本包做了什么、为什么、风险

## 1. 本包没有改任何候选源码

B 是**测量包**，不是改造候选的包。四个算法源（combo / quant / V5 / combined）一个字节未改，
本轮只在派生副本上按已声明方案插 nop（--anchor norm --comp-words），并登记派生 bios SHA。

## 2. 做了什么

1. B1 零构建三态判定：从 A 的四份符号表逐符号比对 → P2=PIN_FUNC_ALIGNED，P1/P3/P4=REORDER_INFEASIBLE。
   （复核了 planner 的初判：结论一致；但发现按名字朴素配对会把两个翻译单元里的同名 static 函数配错，
   会伪造出 +212/+36 的假 size 差 —— 已改用 (name, 出现序号) 配对。）
2. B2 只对 P2 做受控构建与运行：C0p（comp-words 58）/ A0p（comp-words 24），两成员 rom 均 46,228 B，
   bios 与 S4 的 C-norm / A-norm 逐字节相同；跑 q02/q06，四条 digest 全等于归档。
3. B3 对 P1/P3/P4 只做一次替代控制（Δinstructions%，预登记判据），可加性残差 −0.56%/−0.41%，均在 1% 内。
4. B4 第二布局 T2 = T1 + 208 B（comp-words 110 / 76），两成员同时重建重跑 q02，drift 0.312 pp，D 取 0.58。
5. B5 入围判定：无候选入围，NO_GO，分类=测量条件。

## 3. 预期收益 / 已知风险

- 预期收益：给出「V5 相对 combo」在两题上的受控答案（p=2.5050 / 7.4791 pp，mean 4.9921 pp，r=4.52%/3.77%），
  并把「量化复用 / 叠加版到底好不好」明确收口为「本轮测不出」。
- 风险 1：钉住配方本身改变整段 .text 落点，session 对落点敏感（见 side-effects.md / mechanism.md 第 4 节），
  所以 p(q) 只在「这一对钉住后布局」内成立；drift 只覆盖 +208 B，不覆盖配方本身的位移。
- 风险 2：本轮把唯一一次第二布局用在 P2（因为候选对全部 REORDER），与 profile 第 6 节的「候选+A0」字面不同，
  已在 drift.md 第 5 节写明理由与后果。
- 风险 3：「quantize 6→1」无法由静态调用点复现（实测 6→7），已在 alt-control.md 标未复核，不让它承载数字。
- 风险 4：A 的 build4.py pad 分支有 bug，本轮用新增 B/build4b.py 修，未改 A 的工具；S4 SHA 相等可作交叉证明。
