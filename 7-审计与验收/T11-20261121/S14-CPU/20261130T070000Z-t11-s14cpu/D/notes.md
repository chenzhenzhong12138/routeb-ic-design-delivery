# D/notes.md · s14c1 探针 v2：插桩不改算术的逐点说明 + 未做到的部分

## 1 mcycle 位宽：先确认，再动手

- 父版/探针都用 csrr mcycle。本工程里 mcycle 是 32 位 CSR（低半部），mcycleh 是高半部；
  student_mini_native_session.c 第 10–24 行的 counter() 用「读 hi / 读 lo / 再读 hi，不相等就重读」拼 64 位。
- 探针**不拼 64 位**，只读低 32 位，并且**只做同一时刻的差值**（t1-t0 按 uint32 回绕），累加进 uint64。
- 安全条件 = 单次差值 < 2^32。本轮实测上限：q06 整会话（= generate 全函数）**7,984,561** 周期，
  相对 2^32 = 4,294,967,296 有 **538 倍**余量；最大单段是 lm_head 列循环 1,200,423 周期，余量 3,577 倍。
- ⇒ 结论：**不需要 mcycleh**。GENSPAN 用 32 位差累进到 uint64，打印成 64 位十进制（GENSPAN=2631724）。
- 反证条件：若某题的 generate span 接近或超过 2^32，此结论失效；本轮实测把这种可能排除了。

## 2 「插桩不改算术」的逐点说明

对照 E/src/probe/probe.diff（254 行，+94/−8）。每一处插入都属于下面六类之一，没有一处改到数值路径：

| # | 插入点 | 插入内容 | 为什么不改算术 |
|---|---|---|---|
| 1 | 文件头 | #include <stdio.h>、pr_c/pr_n 数组、pr_rd()、pr_flush() | 只增符号与静态数组，不参与任何表达式 |
| 2 | quantize() 入口/出口 | 两次 pr_rd() 与 pr_c[_site]+= | 峰值扫描、s=peak?clamp(peak/127):1、rne_float(x[i]/s)、int8 饱和语句逐字未动 |
| 3 | matmul_q() / matmul() 入口/出口 | 同样的两次 pr_rd()；matmul 里额外 pr_site=80+id … pr_site=5 | 累加 acc+=(int32_t)a[k]*(*p)、y[j]=rounded((float)acc*s)、指针/步长/顺序逐字保留；pr_site 只改计时槽位归属 |
| 4 | norm() | 三次 pr_rd()；牛顿循环里 float nr=0.5f*(root+target/root); if(!first && nr==root) first=j+1; root=nr; | **唯一的语义接触点**：原式 root=0.5f*(root+target/root) 被写成「先算到 nr，再 root=nr」。同一操作数、同一运算顺序、同一软浮点库调用（__divsf3→__addsf3→__mulsf3，见 §3 反汇编），float 到 float 赋值无精度损失 ⇒ 逐位相同；if 只读不写 |
| 5 | rope() / generate 的 embed、attention、expert、logits 循环、增量量化循环 | 循环外一层 t_a=pr_rd(); … t_b=pr_rd(); | 循环体逐字未动；读 mcycle 无副作用 |
| 6 | generate 结构 | 序言一次、每步首尾各一次、出口一次；步末尾一次性打印 | length/rows/start 的推进、result->tokens[result->count++]=best、if(best==4) break、step_complete 调用位置全部保持原位置 |

**端到端证据（比逐点论证更硬）**：PROBE2 与 PARENT 的 console.norm.digest 逐字相同——
q02 都是 324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0，
q06 都是 88953f841b504d473bc17f6ce5648ef3d265a7e1e2c0abb02ad46230399428c0。
norm_console.py 第 8–26 行只保留 token/status 两类字段（丢弃 cycles 与 elapsed_cycles），hidden/logits 全量入 digest，
所以「digest 相同」= **每一步 16 个 hidden + 256 个 logits 的 bf16 位模式逐位相同**。

## 3 反汇编对拍（证明 root=nr 与原地赋值是同一串指令）

norm 是独立符号（0x3358，116 条指令），牛顿循环**没有被展开**：

    li   s0,12            # 0x3410  12 次
3414: mv   a1,s2
      mv   a0,s1
      jal  __divsf3       # target/root
      mv   a1,s2
      jal  __addsf3       # root + target/root
      mv   a1,s3          # 0.5f
      jal  __mulsf3
      addi s0,s0,-1
      mv   s2,a0          # root = nr
      bnez s0,3414        # 0x3438 回边

循环体 10 条 + 3 次软浮点调用；root 只是寄存器 s2 的一个值，"先算 nr 再赋值" 与 "直接赋值" 在机器码层面是同一个 mv s2,a0。

## 4 未做到的部分（据实记录）

1. **seg95（步内残差）没有逐项拆开**：q02 1.92%、q06 2.04%。已知构成是 cache 峰值扫描、value[]=bf(attended)、
   final_hidden 写出、指针/边界设置与每次 pr_rd() 前的地址计算，但**没有单独计时**。要拆需再加 3–4 个槽位重编重跑，本包按 45 min 预算停手。
2. **探针内联开销无法与落位效应分离**：去掉末尾打印后 PROBE2 反而比 PARENT 少 52,813 / 49,862 周期（多 12.8 万条指令）。
   本包不给「探针常数」，也不建议把 PROBE2 的周期数当父版的替代。
3. **δ_PAD 噪声地板未测**：PAD 臂属 c2；因此 lm_head 的推算收益里有多少会被落位吃掉，本包**无法判定**。
4. **只跑了 q02/q06**：12 题扩样属 c2。牛顿不动点分布只在这两题上观测（71 次调用，k∈[3,6]），**其它题未知**。
   c2 若依赖「k ≤ 6」这一假设，应先在 12 题上复测直方图。
5. **BIOS 侧开销未测**：cpu.cycles 只覆盖 generate（见 attribution2 §0(a)），启动/ROM 校验/退出不在本指标内，本包不声明其值。
6. **git 绑定不可得**：workroot 不是 git 仓库（profile §8.2 已记缺口，由 s14e1 出补齐方案）。

## 5 恢复起点

- 探针源：E/src/probe/student_mini_native_nano.probe2.c（sha256 33e8ded00d7162ea064bea695569ec8dfdec94c9a26dbc0b843de70987c45e84，21,397 B）。
- 重编重跑：见 B/build-probe.md §2、§3（换根 + mv 掉 .o + make）；运行包与构建树都在 W/c1，可直接复用。
- 追加槽位的改动只会落在 pr_flush() 的槽位清单与对应 t_a/t_b 上，不影响既有槽号。

## 6 round1 修订（探针 v3）

tester 的 S2 失败项逐条修在 src/probe/student_mini_native_nano.probe3.c（v3）；§2 的「插桩不改算术」论证对 v3 同样成立——
v3 只多了四处 t_a=pr_rd() … t_b=pr_rd() 包裹与打印格式，没有一处改到数值路径（diff 见 src/probe/probe3.diff，+112/−8）。

- 新增真量测槽 16 cache 峰值扫描 / 17 index_cache 峰值扫描 / 18 value 转换 / 19 final_hidden 写出（父版 256/257/286/304 行）。
  这四块原先被塞在 seg95 余额里，现在有各自的 mcycle 括弧：18,669 / 55,373 周期。
- pr_n[97]=1，冲洗段以 SEG slot=97 derived=0 出现在 dump 里（该值不含打印它自己那一行）。
- seg95/seg96 打 derived=1，C/probe 的 CSV 加 derived 列；不再有 seg=99 这一行。
- 量测覆盖度：q02 98.322%、q06 98.455%（分母 session）。v2 的 seg95 占比是 1.920% / 2.039%，
  q06 当年就 >2%，round0 报告里「两题都满足 ≤2%」是错的，已在 attribution2.md §1 改正。
- §4 第 1 条（seg95 未拆开）在 v3 部分解决：四块胶水已单独计量，剩余 seg95 = 41,510 / 120,456 周期。
