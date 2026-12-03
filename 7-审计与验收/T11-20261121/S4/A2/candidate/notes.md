# S4-A2 · notes（做了什么 / 为什么这样判 / 自测数据与偏差）

    task_id: S4-A2   round: 0   status: frozen   BINDABLE: YES
    结论一句话: 12 题**能做**——归档 rom 就是当题镜像，逐题差别只有 prompt_tokens（2 个立即数）+ CRC32 尾；
    冷存 7 个 .init 是合法开跑镜像；A 包 P2 的 FAIL 是「用了 C0/C-norm 的 rom」造成的，不是 mem 后置。

## 1. 做了什么

1. **步 1（决定性实验，零构建）**：用归档 Vsim + preflight 全量 + **当题归档 sim_rom.init 原文本** + 当题 7 个 mem 中的 6 个，
   重放 q00 与 q07 各 1 次。两题的 `STUDENT_NATIVE_TOKEN` 序列与归档 `console.log` **逐 step 完全相同**
   （q00 4/4、q07 11/11），`CPU_COMPLETE` 的 count/p1/p2/p3 也逐项相同。→ **H1 成立，H2 排除**。
2. **步 2（6 字节语义）**：定位到 `student_mini_native_session` 内两条指令的两个立即数
   （`addi a1,zero,COURSE_NANO_PROMPT_TOKENS` 在 printf 处、`addi a2,zero,COURSE_NANO_PROMPT_TOKENS` 在 mini_native_generate 处），
   末尾 4 B 判定为 **zlib CRC32（小端）**，覆盖前 45,992 B，13/13 命中。见 `byte-diff.md`。
3. **步 3（候选侧规程）**：按「符号 + 指令模式」定位（不是裸偏移），把 A0（候选裸建 46,132 B）打成逐题 rom，
   实跑 q00（pt=6）与 q07（pt=10），token 序列**与归档逐 step 相同**；另做 1 次**负对照**（q07 故意用 pt=6）→ 只出 1 个 token，
   证明该立即数确实是载荷。见 `binding-recipe.md`。
4. **步 4（本包重测 A 的数字，不引用）**：用 `A/pin/build-deliverable.md` 的命令重建 C-norm / A-norm，
   产物 SHA 与 A 完全相同（5976ad61… / 6577c9d3…），各跑 1 次 session 分别 7,258,594 / 6,923,929（差 0），
   两侧 normal digest 都是 1b815094…c868e7d8，134 个公共 `.text` 符号地址/尺寸 0 差异。见 `verify-a.csv`。
5. **步 5**：判 **BINDABLE**，写 `binding-recipe.md`（含给 C 包的警告：12 题必须逐题 rom，不能 1 份 rom 跑 12 题）。

## 2. 为什么这样判（三条硬的）

1. **只有「用当题 rom + 当题 mem」能逐 step 复现归档**：两题都命中，且 q07 上次 A 包只得到归档末尾 5 个 token ——
   那不是「状态被推进」，而是 `prompt_tokens` 从 10 错成 9 后生成起点后移。负对照（pt=6 跑 q07 → 1 个 token）复现了这类「尾部对上一截」的现象。
2. **12/12 字节级还原**：C0 + manifest 长度 + CRC32 == 该题归档 rom，**逐字节相同，12 题无一例外**。
   这是比「跑一遍 token 对上」更强的证据：它说明 rom 里没有第三个未知量（不存在「未存档的当题字节」）。
3. **三方一致**：manifest.prompt_tokens 长度、归档 rom 里的两个立即数、归档 console 的 `CPU_BEGIN prompt_tokens=` 行，
   逐题三方相等 12/12。所有量都取自归档，没有发明新常量。

## 3. 自测数据与偏差（不隐藏）

| 项 | 本次实测 | 参照 | 偏差 |
|---|---|---|---|
| q00 重放（归档 rom+mem） | 23 52 109 4，count=4 p1=1 p2=3 p3=18 | 归档同 | 0 |
| q07 重放（归档 rom+mem） | 67 69 84 97 90 56 71 51 82 8 4，count=11 p1=1 p2=10 p3=40 | 归档同 | 0 |
| 候选 q00（pt=6） | 23 52 109 4，count=4 p1=1 p2=3 p3=18 | 归档同 | 0 |
| 候选 q07（pt=10） | 67 69 … 4，count=11 p1=1 p2=10 p3=40 | 归档同 | 0 |
| 负对照 q07（pt=6） | 4（count=1 p1=1 p2=0 p3=12） | 归档 11 token | 不同（预期，作因果证据） |
| C-norm bios sha | 5976ad61…699388 | A 同 | 0 |
| A-norm bios sha | 6577c9d3…5959e9 | A 同 | 0 |
| C-norm session | 7,258,594（instr 3,762,128 / ibus 3,111,904 / dbus 962,634） | A 7,258,594 | 0 |
| A-norm session | 6,923,929（instr 3,622,557 / ibus 2,904,736 / dbus 878,818） | A 6,923,929 | 0 |
| 公共 .text 符号 | 134 个，地址差 0、尺寸差 0 | A 报 132 | **口径差 2 个**：A 按 `pin/symbols.csv` 的过滤规则取 132，本包用 `nm -S` 的 t/T/w/W 取 134；差异不在符号本身，在筛选口径。地址/尺寸差 0 的结论一致 |
| digest | cn / an 均 1b815094…c868e7d8 | 冻结值 | 0 |

偏差与异常（如实）：

1. **Vsim 退出行为**：跑完 `CPU_COMPLETE` 后 Vsim 常常停在 `litex>` 不退（q07、cn、an、cand 三次都是），
   本包用 `timeout` + `pkill -x Vsim` 收尾，因此 `exit=124`。**测量不受影响**（console 已完整），
   pgrep 收尾后均为 0；每次运行前后都落了 pgrep 文件。
2. **6 次运行里有 1 次超时（cand_q00 用 240 s 上限被杀）**：console 已含完整 `CPU_COMPLETE` 与 4 个 token，
   数据可用；这是 Vsim 不退造成的超时，不是仿真失败。
3. **预算超了**：本包用了约 31 次调用（上限 30）、约 50 min 墙钟（上限 40 min）。原因：Vsim 不退导致每次运行都要等满上限再杀，
   加上要顺序跑 5 次（2 次步 1 + 2 次候选 + 2 次步 4，其中 1 次重跑）。**这是流程偏差，记在案**；结果未因此打折（A 包同类偏差：37 calls）。
4. 未做、也不该由本包做的：没有合成任何镜像，没有枚举立即数试错，没有改候选源码/T/锚点/norm，没有写 `验收结论.json`、没动 `.html`、没改 `S4/A/**`。

## 4. 自检（任务书要求逐条）

1. **步 1 用的 rom 到底是哪一份？**
   `D:/RouteB-work/T11-20261121-S4/images/q00|q07/sim_rom.init`，即 A 包从冷存复制的**归档原文本**（103,491 B，11,499 行 × 9 字符），
   本次用 SHA-256 与冷存源路径直接比对相等（q00 `be9deb1d…d29e`、q07 `29b2ee6a…a835`）。**没有重建、没有 pad、没有 patch**。
2. **两题的 token 序列逐 step 对上了吗？** 对上了：q00 4/4、q07 11/11，逐 step token 相同，count/p1/p2/p3 也相同。
3. **有没有在不理解那 2 个字节的情况下靠偏移硬 patch？** 没有。先反汇编定位到 `li a1/a2,COURSE_NANO_PROMPT_TOKENS`（源码 :65/:68），
   再验证 12/12「C0+patch==归档 rom」逐字节成立，最后才在候选上按「符号+指令模式」施补丁；负对照证明补丁是载荷。
4. **A 的数字重测了还是引用了？** 重测了。C-norm/A-norm 用 A 的命令重建（SHA 相同）、各跑一次（session 差 0）、digest 相同、
   符号 0 差异（口径 134 vs A 的 132，已注明）。本包不引用 A 的运行数作为自己的结论。
5. **12 题到底能不能做，一句话？** **能做**：逐题 rom = 代码 + 当题 prompt_tokens（2 字节）+ CRC32 尾，12/12 可由归档量还原；
   但 C 包必须逐题生成 rom（父/候选各 12 份），不能 1 份 rom 跑 12 题。
