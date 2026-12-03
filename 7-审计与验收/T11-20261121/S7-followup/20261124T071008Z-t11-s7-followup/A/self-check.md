# A/self-check.md · S7F-A 自检（状态行）

    status: frozen（本包已停手，不再改任何构建或运行）
    最后更新：2026-11-24T15:55（由收口脚本回填本文件真实 mtime，杜绝未来时间戳）
    env_preflight: OK（Wsl/E_ACCESSDENIED 本轮未复现）
    builds: 4/4
    q02_digest_match: 4/4
    A_state: READY（本包自判；PASS 由 tester 出）

## 1. 任务书要求修的四件事：原实现问题 → 改法

### 1.1 构建入口（`tools/s4a_build.py` → `tools/build4.py`）

- **原实现问题**：`build()` 第一行 `if os.path.isdir(b): shutil.rmtree(b)`，直接违反「禁止批量删除」（profile 第 9 节第 19 条）；
  `DL/IMG` 是模块级硬编码、缺存在性断言；`.o/.d` 清理只删不记账；构建完不校验真正编进去的源。
- **改法**：
  1. 删掉 `shutil.rmtree`，改为 `os.rename(b, b + '.superseded-' + 时间戳)`（移动，不删）。本轮实际发生 2 次：
     `build/Q0.superseded-20261124T152942Z`、`build/M0.superseded-20261124T153011Z`。
  2. `DL/IMG` 改显式常量，入口处 `assert os.path.isdir(DL/IMG)`；IMG 仍指只读课程镜像目录，内容零改动。
  3. `.o/.d` 只删 `build/<bid>/software/bios/` 下的 `*.o`、`*.d`，逐条记文件名与数量（每版 39 条），
     落 `A/od-removed.csv` 与 `builds.csv` 的 notes 列；不递归、不越出该副本目录。
  4. 构建后读回 `build/<bid>/course/software/student_mini_native_nano.c` 并断言其 SHA == 传入源文本（含 pad 后文本）的 SHA，
     相等才继续 make；结果写 `compiled_src_sha`（四版全部等于声明源 SHA）。
  5. 配方一字未改：`--root/--src/--bid/--anchor/--comp-words` 语义不变；K=24 words；锚点在函数体首行；
     `--comp-words` 的差分仍打在 `mini_native_scalar_expert` 首行。本轮四版都是裸建（无 `--anchor`）。

### 1.2 nm 类型列（request 第三.2 节的坑）

- **原实现问题**：`S7/A/build-commands.md` 里 `awk '$4=="t"||$4=="T"'` 筛的是**名字列**，真正的类型列（第 3 列）没被用上。
- **改法**：`nm -n -S --defined-only` 输出按空格切分后 `addr=p[0], size=p[1], type=p[2], name=p[3]`；
  断言表行数 >100（实测 204/206）、热函数 `student_mini_native_session` / `mini_native_scalar_expert` / `matmul` / `quantize` 都在，
  Q0/M0 另外要求 `matmul_q` 族存在。
- **实测发现**：GCC 把 `matmul_q` 常量化成 clone，符号名是 `matmul_q.constprop.0`（Q0 0x3c6c/0xd0，M0 0x3cf4/0xd0），
  故断言按前缀判定；写死全名会误报缺失。

### 1.3 逐题 ROM 入口（新写 `tools/rom12.py`）

- **原实现问题**：`tools/a2_recipe.py` 把 W/A 目录与题号写死、会写回 S4；`s4a_bind.py` 也不接受真实参数。
- **改法**：新入口**真接受** `--root --bid --questions --out`。逻辑照 `S4/A2/binding-recipe.md` 第 1 节：
  取 `student_mini_native_session` 符号范围 → 4 字节对齐扫 OP-IMM/addi/rs1=x0/rd∈{a1,a2} → 命中必须恰为 2 且 rd 恰为 {a1,a2}
  → 两个 imm 改成该题 `prompt_tokens`（**逐题读 `<12题归档>/<NN>/image-manifest.json`，禁硬编码**）
  → 重算尾 4 B `crc32(bios[:-4])` → 写 `sim_rom.init`（每行 8 hex）。
  每份落盘后立刻回读自校验：再解一次 imm == 该题 prompt_tokens、CRC 自洽。
  8 份 rom 全部 `selfcheck_imm=True / selfcheck_crc=True`、`imm_hits=2`。
  未运行 `a2_recipe.py`，也未向 S4 写任何字节。
- **路径纠正**：任务书写的 `.../QQ/image-manifest.json` 不存在，真源是 `00..11` 每题一份（profile 第 1 节的写法）。

### 1.4 运行入口（新写 `tools/run1.py`）

- **原实现问题**：`s3_one.py`/`s4a_run.py` 里 `pkg.terminate()` 只管子进程不管进程组；等跑完的判据写死成
  `CPU_COMPLETE count=5`；归一化前没有 `tr -d '\r'`；空输出没有非空判据。
- **改法**：`subprocess.Popen(..., preexec_fn=os.setsid)` 起 Vsim 并记 `vsim.pid`；轮询 `console.log` 出现
  `STUDENT_NATIVE_CPU_COMPLETE` 即停，超时 300 s 记 `timeout=true`；结束后只 `os.killpg(os.getpgid(自己记录的 pid))`，
  绝不 `pkill -x Vsim`；前后各落一次 `pgrep -x -c Vsim`。
  CPU 行用任务书给的正则逐字匹配，**每对取第二个数**（绝对累计）作 session/instr/ibus/dbus；
  TTFT = steps[0].elapsed，decode = 相邻 elapsed 差均值；非空判据：`n_token>0` 且 hidden 合计 64、logits 合计 1024
  （4 步 × 16/256）、每步宽度不是 16/256 记 anomaly；
  归一化 = `tr -d '\r' < console.log > console.raw` 后**原样**调 `norm_console.py`。

## 2. 自测结果（本包自判，不作 PASS）

| 项 | 结果 |
|---|---|
| 四源 SHA vs profile 第 3 节 | 4/4 逐字节相等 |
| 父链反打（`-c core.autocrlf=false -c core.eol=lf`） | combo+t10→Q0 TRUE；combo+p3→A0 TRUE；combo+t10+p3→M0 TRUE |
| 四版构建 | 4/4 成功；compiled_src_sha 4/4 == 声明源 SHA |
| 符号表 | 204/206 行（>100）；热函数 4/4（Q0/M0 另 matmul_q.constprop.0） |
| 逐题 ROM | 8/8 imm_hits=2、selfcheck_imm=True、selfcheck_crc=True；C0 q02/q06 与归档 rom 逐字节相同（2/2） |
| q02 冒烟 digest | 4/4 == 324c7cb8…df7b0 |
| token / 完成标记 | 4/4 token=23 52 109 4；4/4 count=4 p1=1 p2=3 p3=14 |
| 输出非空 | 4/4 n_token=4、n_hidden=64、n_logits=1024、anomaly 空 |
| 单实例 | 每次 pgrep 前 0 / 后 0；只 kill 自己 PID（2623 / 2643 / 2663 / 2683） |

## 3. 跨轮比对（只作参照，不作结论）

S4 同工具链同题参照：combo=3,980,419；V5=3,800,443 cycles。本轮裸建实测：C0=3,729,137；A0=3,667,981。

    baseline_drift=CROSS_RUN_DIFF；C0 3,729,137 vs 3,980,419；A0 3,667,981 vs 3,800,443。

差异可解释、**未去凑**：S4 那两个参照值是 **T=46,228 的受控 pinned 构建**（S4/C/runs/q02/{C,A}/run.json），
本轮是**裸建**（C0 45,996 / A0 46,132），T 不同、代码落位不同 ⇒ cycles 必然不同。本包按任务书只记录，不解释成收益、不做性能结论。

## 4. 越界自查

「我这一次改动，超出任务书一个字了吗？」没有：
- 未改 `.sv/.v`；未跑 synth/place/route/STA；未改 S4/S6/S7/8-本轮实验 任何文件（只读引用）。
- 未使用任何批量删除命令（批量删除命令字面、`shutil.rmtree`、`find -delete` 在三个新脚本里命中 0）；唯一删除 = `__pycache__`（1 个目录）与构建副本内 `bios/*.o|*.d`（4×39 条，已逐条记账），另加 r1 记账的 3 个自建临时文件（见 `od-removed.csv`）。
- 未 `pkill -x Vsim`；同一时刻只有一个 Vsim。
- 交付树内零构建产物（`.o/.elf/bios.bin/sim_rom.init/Vsim` 全在构建根）；`A/` 下只有 md/csv/json/log/norm/digest。
- 未申请权限升级、未写 sandbox_permissions、未换工具链、未换仿真器。

## 5. 已知限制（留给 tester / B 包）

1. 本轮只实跑 q02（四版）；q06 只生成并自校验了 ROM，未实跑，故 A-F5 覆盖 q02 一题。
2. `quantize` 调用点分布：C0/A0 = 6 处（`matmul` 1 + `mini_native_generate` 5）；Q0/M0 = 7 处（`matmul` 1 + `mini_native_generate` 6）。
   **session 体内 0 处**——「session 内调用点」按字面是 0，按函数分布才可读，`disasm.md` 两个都给了。
3. bare 数字只作绝对水位与身份核对，不得当收益（profile 第 5 节）。
4. **A-F7（M0 数值合同）在 r0 未写**——属已知缺口，tester 实测关键词命中 0，identity.md 只给了源码双差（那是 A-F2 的判据）。
   r1 已补 `A/numeric-contract.md`（四段齐全：代码摘录 / int8×int8→int32 可结合 / quantize 确定性 1==6 / 运行级证据 + 边界）。这是账务问题，认下，不解释。
