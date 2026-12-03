# T11 · 清场协议（移走，不删除）

## 0. 目标

工作树 27.15 GB / 77,833 文件 → **≤3.5 GB**，保留全部可核查证据，冷存可回滚。

**原则：先移后删，移动前清单，移动后复验。** 不使用 `Remove-Item` / `del` 处理任何非 `__pycache__` 路径。

## 1. 实测现状

| 类别 | 数量 | 占用 | 处理 |
|---|---:|---:|---|
| `libc.a` / `_libc.a` / `__libc.a` | 132 | **11.18 GB** | 移出（可由工具链重建） |
| `Vsim` 可执行 | 52 | 529 MB | 保留 2 份，其余移出 |
| `soc/gateware` 构建树 | 55 | — | 移出 |
| `obj_dir` | 38 | — | 移出 |
| `9-GPU复现/tools` | — | 2.67 GB | 移出（installer 不进交付） |
| `9-GPU复现/downloads` | — | 1.69 GB | 移出 |
| `__pycache__` | — | — | 直接删 |

其中 12 个 `nano-fixedrom-frozen-combo-*` 各 291.9 MB，装的是同一套构建产物，只差输出日志。

## 2. 每个实验目录的保留清单（白名单）

**留**：
- `status.json` / `summary.json` / `验收结论.json` 等收据
- `console.log`、`*.disasm`、`host-golden.json`
- `image/`（`image.bin`、`manifest.json`、`loader.bin`）
- 源码 diff / `.patch`
- 该实验**自己**的输入与输出

**移出**：`soc/software/**`（`*.a`、`*.o`、`*.d`）、`soc/gateware/**`、`obj_dir/**`、`sim.v`、`sim_mem_*.init`、重复的 `Vsim`。

## 3. 流程（严格按顺序）

1. **盘点**：生成 `COLD-MANIFEST.csv`（路径 / 字节 / SHA256 / 类别 / 理由），只读。
2. **试运行**：输出"将移动 / 将保留 / 将删除"三份清单与总量，**不执行**。人工确认后进入下一步。
3. **移动**：到 `D:\RouteB-cold\T11-<时间>\`，保留原相对路径。
4. **复验**：`python audit_delivery.py` 返回码与清场前一致；随机抽 20 个证据 SHA 复核。
5. **记录**：`CLEANUP-REPORT.md` 写清移动量、保留量、复验结果、回滚命令。

## 4. 回滚

冷存目录带 `MANIFEST.sha256` 与 `RESTORE.ps1`（按 CSV 反向 copy）。任何复验失败 → 立即回滚，不得继续 S1。

## 5. 验收

- 工作树 ≤3.5 GB
- `audit_delivery.py` 返回码不变
- 任取 20 条证据可从 `验收结论.json` 追溯到 SHA 并核对通过
- 打包预检的展开体积降至 **≤1.2 GiB**（当前 2.90 GiB）
