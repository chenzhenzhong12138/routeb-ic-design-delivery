# S9G-A · restore.md — 冷存下载包清点结论

生成：2026-11-26（run 20261125T195013Z-t11-s9-gpu, task S9G-A, round 0）  
清单：`restore.csv`（21 行，字段 pkg/expected_sha256/expected_bytes/found/actual_sha256/decision）  
比对基准：`9-GPU复现/toolchain-downloads.json` 的 path/sha256/bytes（未手算任何 SHA）  
清点对象：`D:\RouteB-cold\T11-20261121T0710Z\9-GPU复现\downloads\**`

## 结论（一句话）

**原始下载包缺 2 组共 4 段**（`chipstar/ubuntu/focal/chipstar.tar.bz2` 1 包；`llvm-vortex/ubuntu/focal/llvm-vortex.tar.bz2.partaa|partab|partac` 3 段），因此这 4 段**改用冷存安装树 `.../9-GPU复现/tools/<pkg>` 直接复制**（decision=copy-installed），**全程不联网下载**。

## 逐组结果

| pkg | 段数 | found | actual 与 expected 一致 | decision |
|---|---|---|---|---|
| chipstar/ubuntu/focal/chipstar.tar.bz2 | 1 | 0 | —（目录空） | copy-installed |
| llvm-vortex/...partaa, partab, partac | 3 | 0 | —（目录空） | copy-installed |
| pocl/ubuntu/focal/pocl.tar.bz2 | 1 | 1 | 是 | copy-installed |
| riscv32-gnu-toolchain/...partaa…partak | 11 | 11 | 是 | copy-installed |
| libc32/libc32.tar.bz2 | 1 | 1 | 是 | copy-installed |
| libcrt32/libcrt32.tar.bz2 | 1 | 1 | 是 | copy-installed |
| verilator/...partaa, partab, partac | 3 | 3 | 是 | not-needed（本轮不构建 verilator） |

合计：21 段；found=17，missing=4；found 的 17 段 actual_sha256 与 json 期望值**逐条全等**。

## 说明

1. 即使 pocl / riscv32 / libc32 / libcrt32 原包在，本轮统一走 **copy-installed**（A2 只复制冷存 `tools/` 安装树），避免出现「解包」与「安装树」两套来源，provenance 单一。原包保持原样，未解包、未删除。
2. `downloads/riscv32-gnu-toolchain/ubuntu/focal/riscv32-gnu-toolchain.tar.bz2.partaj.rejected`（43,760,709 B）是 json 之外的额外文件，非期望段，忽略；对应 `partaj`（52,428,800 B / bc853a8e…）在且 SHA 一致。
3. `downloads/openram-b2b069c`、`openroad-*`、`magic-8.3.306` 与本轮无关，未使用。
4. 未下载、未改动冷存任何文件（全部只读读取）。
