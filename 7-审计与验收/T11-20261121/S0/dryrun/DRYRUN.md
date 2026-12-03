# T11 S0 清场 · 试运行清单（执行前记录）

> 本文件是 2026-11-21 14:11 的**执行前**记录，保留原样。执行后的最终账（含第二批去重）见 `../CLEANUP-REPORT.md`。

- 盘点时间：2026-11-21T14:11:46+0800
- 工作树：`D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付`
- 冷存目标：`D:\RouteB-cold\T11-<UTC>`（保留原相对路径）
- 审计保护集：2479 个文件（audit_delivery.py 运行期实际打开并校验）

## 总量（1 GB = 10^9 B；括号口径 GiB = 2^30 B）

| 动作 | 文件数 | 字节 | GB | GiB |
|---|---:|---:|---:|---:|
| 将移动 | 51,250 | 23,706,014,029 | 23.706 | 22.078 |
| 将保留 | 24,200 | 3,431,176,295 | 3.431 | 3.196 |
| 将删除 | 2,507 | 39,491,384 | 0.039 | 0.037 |
| 合计 | 77,957 | 27,176,681,708 | 27.177 | 25.310 |

**清场后工作树 = 将保留 3,431,176,295 B = 3.431 GB = 3.196 GiB**（目标 ≤3.5 GB）

## 将移动（按类别）

| 类别 | 文件数 | 字节 | GiB | 理由 |
|---|---:|---:|---:|---|
| LIBC_ARCHIVE | 142 | 12,436,212,318 | 11.582 | 静态 libc 归档，工具链可重建 |
| GPU_TOOLS | 20,508 | 2,625,777,579 | 2.445 | GPU 工具链安装树（安装器不进交付；冷存可回滚） |
| OBJ_DIR | 1,491 | 2,601,370,454 | 2.423 | Verilator C++ 构建中间目录，可由 RTL 重建 |
| GPU_DOWNLOADS | 3,915 | 1,767,170,902 | 1.646 | GPU 源码/安装包下载缓存，可重新获取 |
| GIT_TMP_PACK | 1 | 1,326,956,543 | 1.236 | 中断的 git clone 残留 tmp pack，非有效仓库对象 |
| OBJECT | 9,330 | 996,265,828 | 0.928 | 编译中间产物 .o，可由源码重建 |
| BUILD_OBJ | 234 | 334,429,520 | 0.311 | 构建目标目录（Verilator 生成的 C++ 与 PCH） |
| DUP_PHYSICAL_VIEW | 10 | 330,735,350 | 0.308 | 解压工作副本；与保留的同名 .gz 解压后逐字节相同（SHA 见 CLEANUP-REPORT） |
| STATIC_LIB | 421 | 321,995,728 | 0.300 | 静态归档 .a（非 libc），可由源码重建 |
| VENV | 9,771 | 209,513,342 | 0.195 | Python 虚拟环境，sources/setup 可重建 |
| TOOL_ARCHIVE | 5 | 209,455,495 | 0.195 | 第三方工具源码/安装包，官方可重新获取 |
| GATEWARE | 1,333 | 158,501,903 | 0.148 | soc/gateware 构建树（litex/verilator 生成） |
| SIM_BINARY | 15 | 150,656,160 | 0.140 | Verilator 仿真可执行，可由 RTL 重建 |
| TOOL_DEBUG_BIN | 5 | 129,791,771 | 0.121 | Verilator 调试/辅助二进制，未参与任何已记录构建 |
| SIM_MEM_INIT | 148 | 81,406,512 | 0.076 | 仿真内存初始化转储，可由运行重建 |
| DEPFILE | 3,921 | 25,774,624 | 0.024 | 编译依赖文件 .d，可由源码重建 |

## 将保留（按类别）

| 类别 | 文件数 | 字节 | GiB |
|---|---:|---:|---:|
| KEEP | 21,721 | 2,900,289,884 | 2.701 |
| AUDIT_BOUND | 2,479 | 530,886,411 | 0.494 |

## 将删除

- `__pycache__`：2,507 个文件 / 39,491,384 B（39.5 MB）。协议允许的唯一删除项，其余一律只移动。

## 保留侧大头（前 15）

| 路径 | 字节 |
|---|---:|
| `8-本轮实验/GPU新FF标准单元映射-20261110-v2/generic-checkpoint.il` | 92,998,376 |
| `6-源码引用/原始参考包/physical/gpu/vortex_physical_top_q0/6_final.spef.gz` | 73,728,085 |
| `student-mini-v1-cpu-gpu/physical/gpu/vortex_physical_top_q0/6_final.spef.gz` | 73,728,085 |
| `9-GPU复现/vortex/.git/objects/pack/pack-32cace9ff268d1d9e6278388d3b835bc2843d2ef.pack` | 67,754,670 |
| `9-GPU复现/vortex/tests/opencl/spmv/Dubcova3.mtx` | 62,821,534 |
| `8-本轮实验/GPU新FF标准单元映射-20261110-v2/ff-mapped.v` | 56,969,538 |
| `8-本轮实验/GPU生成规则物理恢复-20261110/inputs/vortex_physical_top_q0/6_final.v` | 55,928,887 |
| `6-源码引用/原始参考包/physical/gpu/vortex_physical_top_q2/6_final.spef.gz` | 51,048,601 |
| `student-mini-v1-cpu-gpu/physical/gpu/vortex_physical_top_q2/6_final.spef.gz` | 51,048,601 |
| `8-本轮实验/GPU生成规则物理恢复-20261110/inputs/vortex_physical_top_q2/6_final.v` | 42,916,573 |
| `6-源码引用/原始参考包/physical/gpu/vortex_physical_top_q1/6_final.spef.gz` | 39,239,381 |
| `student-mini-v1-cpu-gpu/physical/gpu/vortex_physical_top_q1/6_final.spef.gz` | 39,239,381 |
| `8-本轮实验/GPU生成规则物理恢复-20261110/inputs/vortex_physical_top_q1/6_final.v` | 39,051,857 |
| `6-源码引用/原始参考包/physical/gpu/vortex_physical_top_q0/6_final.def.gz` | 36,426,133 |
| `student-mini-v1-cpu-gpu/physical/gpu/vortex_physical_top_q0/6_final.def.gz` | 36,426,133 |
