# 主控已核实的运行环境事实（2026-11-21，lead 核实，planner 直接采信，勿重复探测）

## 主机与执行面
- 主机 Windows 11；工作区 `D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付`。
- 实验必须在 **WSL2 Ubuntu-24.04** 中跑：`wsl -d Ubuntu-24.04 -u root -- bash <script>`。
  WSL 内工作区路径 = `/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付`（中文路径在 bash 内正常）。
- 当前 DSH 会话为完全访问、无审批，pwsh 可直接调用 wsl。run_code 默认 120 s，长命令必须显式给 timeoutMs。

## 工具链现状（WSL 内）
| 项 | 状态 |
|---|---|
| verilator | `/usr/bin/verilator` **5.020**（apt）——**不是**历史绑定里的 5.040 |
| riscv64-unknown-elf-gcc | 13.2.0（apt 已装） |
| picolibc-riscv64-unknown-elf | 未装，apt 可装（1.8.6-2） |
| python3 | 3.12.3；numpy **未装**；litex/migen/litedram **未装**；无 `.venv` |
| 网络 | pypi 可达（HTTP 200），apt 可达 |
| 资源 | 10 vCPU / 8 GiB / / 926G 可用 |

## 关键可行性结论（已实测，不是推测）
1. **归档的预编译 Vsim 可以直接运行**，不需要重装 Verilator、不需要重建 SoC。
   - 取 `8-本轮实验/nano-fixedrom-*/soc/gateware/{*.init,sim_config.js,obj_dir/Vsim}`，
     再复制 `8-本轮实验/NanoCPU可搬移运行包-20261109/clean-runtime/00/modules/` 到运行目录。
   - 缺 `modules/` 时 Vsim 立刻报 `modules.c:57 Error opening file` 后退出（这是唯一的启动前提）。
   - 实测基线目录跑通：`STUDENT_NATIVE_OPERATOR op=1/2/3 = 293328/342286/1264956`、
     session `7184546`，与 `status.json` **逐位一致**；console 含每步
     `STUDENT_NATIVE_TOKEN step=.. token=.. elapsed_cycles=hi:lo hidden=<16 hex> logits=<256 hex>`，
     以及 `STUDENT_NATIVE_CPU_COMPLETE count=5 p1=1 p2=4 p3=26`。
   - 结论：**token / hidden / logits 的逐位比对素材在 console 里现成存在**，不需要新加打印。
2. `soc/gateware/sim_rom.init` = `soc/software/bios/bios.bin` 的逐字 hex：11505 行、每行 8 位十六进制 + \n，小端字序。
   `status.json.rom_init_words = 11505` 与此吻合。
3. BIOS 构建入口在源码树里，未丢：
   `student-mini-v1-cpu-gpu/sources/integration/litex/native_nano_bios/Makefile`（include 上游 bios Makefile），
   需要 `COURSE_ROOT` / `COURSE_NATIVE_IMAGE_DIR` / `SOC_DIRECTORY` 与 `../include/generated/variables.mak`。
   一份可用的 `include/generated/` 已封存在历史 run 目录：`8-本轮实验/nano-fixedrom-baseline-*/soc/software/include/generated/`。
   C 源：`sources/software/student_mini_native_nano.c`（10,684 B，与基线 run 副本同尺寸）。
4. 12 道冻结题的运行记录在 `8-本轮实验/CPU-Nano固定ROM-组合冻结12题-1794286018612642703/00..11/`（各含 case-status.json / runner.log）。
5. 归档 Vsim SHA = `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf`（Verilator 5.040 构建）。

## 由此推出的硬约束（必须写进 profile）
- **不得用 WSL 里的 verilator 5.020 重建 Vsim**：那会换掉硬件/仿真器身份（E1 来源绑定会失效）。
  所有运行必须使用归档 Vsim 二进制 + 新生成的 `.init`。
- 变体只允许改 **软件副本**（C 源 + 由此重编的 bios.bin / sim_rom.init），不得改 `.sv/.v`。
- 每个变体运行前把 `modules/` 与 `Vsim` 复制进该变体独立目录，禁止共享可变 cwd。
- 串行：一次只有一个 Vsim 进程；长批次用顺序脚本，不得 xargs -P / & 并行。