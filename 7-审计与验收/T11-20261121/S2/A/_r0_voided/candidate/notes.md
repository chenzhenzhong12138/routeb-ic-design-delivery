# notes · S2-T-A（round 0）

## 改了什么
- 只改副本：D:\RouteB-work\T11-20261121-S2\build\<bid>\course\software\student_mini_native_nano.c
- 基线源码与 stride 源码逐字复制（SHA 3d45d0a4… / 1b604eaf…），只插入两段永不执行的填充函数：
  s2_pad_ctx（96 B，位置 head/tail/mid）与 s2_pad_cmp（24 B，matmul 之后）。
- 未改任何 .sv/.v、未重建 Vsim、未写 8-本轮实验/** 与 student-mini-v1-cpu-gpu/**。

## 为什么
del = +24 B，且 +24 全部落在 matmul 内部（norm 起 91 个符号整体 +24），所以 C 侧补 24 B 应能把 norm 之后推回与 A 侧一致。

## del 怎么补的
- T = max(46020,46044) + 96 = 46140；填充函数自带 ret 与对齐余量，实测 T = 46148。
- C 侧 = 46020 + 96 + 24 + 8(对齐) = 46148；A 侧 = 46044 + 96 + 8 = 46148。六个 build 实测全部相等。

## 哪些假设不成立
1. 「used/noinline 的填充函数留在源码位置」不成立：GCC 13.2.0 -Os 把它排到 .text 末尾；
   C1(head) 与 C3(mid) 编译产物逐位相同即证。位置自由度消失，symvec 无法对齐（91/145 不等）。
2. 「300 s 足够跑完一次 session」本轮未成立：V0 在 300 s 内零输出（exit=124）。
3. 「等大 => 只需补 del」在尺寸上成立（全部 46148），在地址上不成立 —— 二者不是同一件事。

## 风险
- status = BLOCKED：受控对未造出、F2 不可计算、无任何 cycles 数值。
- 继续路线：先解决填充可定位（把填充放进一个从不被调用的既有函数体内，或链接脚本层加 section），
  并在开工时先测单次 Vsim 墙钟，再定 k。
