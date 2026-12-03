# GPU-P2B.md · GPU 优化链（S15 P2-A → S18 P2-B）

## 1 父版是谁

S15 P2-A（S12 基线 + 1 hunk）。这是**回顾既有收益时的基线**；**下一刀的对照物是 S18 P2-B 本身**，不是 P2-A。身份见 [ANCHORS.md](ANCHORS.md) 表 2：

- 源码 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/parent/cand_q02_s12.cu` 32,820 B / `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/parent/cand_q06_s12.cu` 32,822 B
- 二进制 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/bin/p2a_q02`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/bin/p2a_q06`，各 154,128 B
- fatbin `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/blob/parent_q02.bin`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/blob/parent_q06.bin`，各 124,476 B

## 2 改了什么

2 hunk（每道题各 2 hunk，diff 共 23 行：+15 / −8）。

**hunk 1**：新增定长 2^15 除法的精确移位实现，把 `rne_div(·,32768)` 的 64 位除法/取余换成 `>>15` / `&32767` 加同一 RNE 判据。绝对值仍走既有的 `gpu_signed_magnitude_i64`（`noinline,optnone`），因为内联 `(a^m)-m` 惯用法会被 SPIR-V 优化器折成 `s_abs`，锁定版 chipStar 运行期找不到 `abs(long)`（`_Z3absl`）。

```cpp
// P2-B：定长 2^15 除法的精确移位实现（等价论证见 evidence/static/equivalence.md）。
__device__ static int64_t rne_div_2p15(int64_t n) {
    // abs 走既有 noinline 接口：内联 (a^m)-m 惯用法会被 SPIR-V 优化器折成 s_abs，
    // 锁定版 chipStar 运行期找不到 abs(long)（_Z3absl）而整支链接失败。
    uint64_t a=gpu_signed_magnitude_i64(n);
    uint64_t q=a>>15, r=a&32767u;
    if(r>16384u || (r==16384u && (q&1u))) ++q;
    return n<0 ? -(int64_t)q : (int64_t)q;
}
```

**hunk 2**：内层 `else` 支按 `score<=maximum` 重排，并把 `exp(0)` 常量化（`course_exp_neg_q15(0)` 恒等于 32768，`rne_div(·,32768)` 在该支上恒等）。

```cpp
} else {
    if(score<=maximum) {
        int32_t added=course_exp_neg_q15(score-maximum);
        denominator+=added;
        for(unsigned j=0;j<8;++j) numerator[j]+=(int32_t)keys[token*12+j]*added;
    } else {
        int32_t old=course_exp_neg_q15(maximum-score);
        denominator=(int32_t)rne_div_2p15((int64_t)denominator*old)+32768;
        for(unsigned j=0;j<8;++j) numerator[j]=rne_div_2p15(numerator[j]*old)+(int32_t)keys[token*12+j]*32768;
        maximum=score;
    }
}
```

保留语义：最终变量分母、累加顺序、舍入与饱和边界都不变；`maximum` 的更新点随重排移动，但每步的「当前最大」不变。

## 3 怎么构建

cucc 单行，按题生成源码，q02/q06 各一件；命令逐字见 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/build/notes.md`（其中 `<repo>` 为仓库根）。日志 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/build3/build-cand_q02_fix.log`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/build3/build-cand_q06_fix.log`，全部 `rc=0`。

```text
cucc -O2 -ffp-contract=off -fno-fast-math -fno-builtin -fno-builtin-abs -fno-builtin-labs -std=c++17 \
  -DVX_CFG_NUM_CORES=1 -DVX_CFG_NUM_WARPS=2 -DVX_CFG_NUM_THREADS=4 -DVX_CFG_FPU_TYPE=STD \
  --offload-pointer-width=32 --hip-path=<chipstar> -L<chipstar>/lib -Wl,-rpath,<chipstar>/lib \
  -Wl,-rpath-link,<repo>/student-mini-v1-cpu-gpu/.../vortex-build/sw/runtime -Wl,-rpath-link,<pocl>/lib \
  -Wl,-rpath-link,<llvm-vortex>/lib -O2 -I. cand_q02_s12.cu -o <...>/work/bin/cand_q02 \
  -L/home/czz/t7-q0/deps/ocl-icd/usr/lib/x86_64-linux-gnu -l:libOpenCL.so.1 -lpthread
```

工具链 cucc `f88916ae993a6b34261f84e27f0ad2242b902031e84c4d4ae9f91c1324784542`。fatbin 124,476 → 124,200 B（−276）。

## 4 运行入口

RTLSIM，全局串行，跑前取 `sim-slot.lock`，同一时刻只允许一个 GPU 仿真进程。

本轮新增的复现入口（绝对路径，默认 dry-run）：`bash /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261201T092942Z-s2-anchor-fix/tasks/s2-fix/work/gpu_repro.sh q02`，真跑加 `--execute`；运行目录 `/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261201T092942Z-s2-anchor-fix/tasks/s2-fix/work/gpu-run/q02/`（cache 与 tmp 都在其下），清单 `/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/relay-runs/20261201T092942Z-s2-anchor-fix/tasks/s2-fix/repro/gpu-entry.json`。下面的旧路径只作历史引用。

```bash
cd 7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/runs/p2b-03/q02/candidate/rep1   # 新 run 用新目录
7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/work/bin/cand_q02 /home/czz/t10/img/q02/image.bin
```

- 镜像：q02 `/home/czz/t10/img/q02/image.bin`（`916941cb…34fda`）、q06 `/home/czz/t10/img/q06/image.bin`（`94d74347…76d96`）。
- env：15 个变量，完整值见 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/runs/p2b-03/q02/candidate/rep1/launch.json`。关键项 `VORTEX_DRIVER=rtlsim`、`VORTEX_PROFILING=0`、`OCL_ICD_VENDORS`、`LD_LIBRARY_PATH`、`POCL_VORTEX_XLEN=32`、`POCL_CACHE_DIR`、`TMPDIR`。
- 计数边界：无插桩设备 session 计数（`instrumentation_found=false`）。

## 5 测了哪些输入

q02、q06，8 腿：父版 4 腿（`p2b-02b`，引用）+ 候选 4 腿（`p2b-03`，新测），每题各 2 重复。

## 6 原始值与差值

| 题 | 父版周期 | 候选周期 | Δcycles | Δinstrs | B_cyc | Δ−B |
|---|---:|---:|---:|---:|---:|---:|
| q02 | 4,868,825 | 4,861,261 | 7,564 | 698 | 652 | 6,912 |
| q06 | 16,130,726 | 16,066,412 | 64,314 | 6,731 | 3,923 | 60,391 |
| **合计** | **20,999,551** | **20,927,673** | **71,878** | **7,429** | **4,575** | **67,303** |

- 指令：q02 495,570 → 494,872；q06 1,626,744 → 1,620,013。
- 访存：q02 read +40 / write +16；q06 read −176 / write +32。
- B 参考值来源：**S17 邻点等长带（652 + 3,923 = 4,575）**，不是本尺寸点的实测，位置维度未采样。67,303 = 71,878 − 4,575 只是扣掉该波动参考值后的算术结果：既不写成通用保底值，也不反推为增益下限。

## 7 正确性

- tokenlines 逐字节相同：q02 `b506fb8b…`、q06 `e9f4b104…`。
- `status=0`；token count q02 = 4、q06 = 11。
- 两重复逐位相同（`reps_identical=true`）。

## 8 判定与边界

- tester PASS（`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/test/report.md`）。
- E1 **BLOCKED**——交付仓库根缺正式版本记录（无 `.git`）。
- 覆盖 2/12（q02、q06），不外推；TTFT / decode 未测；功耗 / 能耗未测。
- B 参考值来自 S17 邻点等长带，非本尺寸点实测，位置维度未采样；扣 B 后的 67,303 不是增益下限；机制归因封顶为「端点差 + 内部一致性」。

## 9 负结果

v2（N1+N3+N4，fatbin 124,288 B）相对 v1 更慢：q02 +33,806 周期、q06 +38,566 周期，**已拒**，不得登记为增益，也不得出现在任何正向证据或增益表述里；原始腿在 `7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/runs/p2b-08/q0{2,6}/candidate_v2/rep{1,2}/`（清单：`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/candidate-v2/manifest.json`、`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/test/evidence/v2/recompute-v2.json`）。

## 10 已知偏差

父版腿实际在 `p2b-02b`（manifest 写 `p2b-02` 是错的，`evidence/table.md` 表头也写成 `p2b-02`，均以 `p2b-02b` 为准）；`7-审计与验收/relay-runs/20261201T023630Z-t11-opt-e4/tasks/p2b/evidence/static/` 下部分文字描述的是被取代的 124,064 B 版。逐条腿索引与更正汇总见 [ANCHORS.md](ANCHORS.md) §3 与 §5。
