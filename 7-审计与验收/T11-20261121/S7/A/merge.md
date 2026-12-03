# S7-A · merge（M0 = V5 + T10 量化复用）与双差判据

    status: 文本层双差判据 **两条都通过**；编译/冒烟 **未做（BLOCKED env）**
    M0:  A/src/combined_nano.c   12,413 B / 270 行 / c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0

## 1. 构造

- 底：`A0 = V5_nano.c`（11,721 B）
- 套：T10 的两个 hunk（`parent-to-candidate.patch` 全文，规整成 `a/nano.c` 头后）
  1. hunk1：在 `matmul` 之前新增 `static void matmul_q(...)`（21 行）；
  2. hunk2：`student_mini_native_session` 的投影段由「6 次 `matmul(normalized[row],...)`」改为「1 次 `quantize(normalized[row],16,actq)` + 6 次 `matmul_q(...,actq,acts,...)`」。
- 结果：M0 相对 V5 **+692 B / +22 行**（与 Q0 相对 combo 的 +692 B 同量；两个 delta 各自都是 692 B，是本轮唯一「可加性」的文本证据，不是收益证据）。

## 2. 双差判据（机械，命令与结果）

```bash
git -c core.autocrlf=false -c core.eol=lf diff --no-index -u -- A0/nano.c M0/nano.c   # 头部改写成 a/nano.c b/nano.c → dM.patch
git -c core.autocrlf=false -c core.eol=lf diff --no-index -u -- Q0/nano.c M0/nano.c   # 同上 → dQ.patch

# 判据 1：dM 反打在 M0 上
cp M0/nano.c rev_m/nano.c && git -c core.autocrlf=false -c core.eol=lf apply -R -p1 --whitespace=nowarn dM.patch
# 判据 2：dQ 反打在 M0 上
cp M0/nano.c rev_q/nano.c && git -c core.autocrlf=false -c core.eol=lf apply -R -p1 --whitespace=nowarn dQ.patch
```

| 判据 | patch | apply -R 返回码 | 反打结果 | 要求 | 判定 |
|---|---|---:|---|---|---|
| 1 (`V5 → M0` 只含 T10 增删) | `dM.patch` 2,540 B / `eb70aa61…d778f8` | 0 | SHA `1f8ade4e…83512`（11,721 B） | 逐字节 == V5_nano.c | **PASS** |
| 2 (`Q0 → M0` 只含 V5 增删) | `dQ.patch` 2,233 B / `d9a600ff…fedd` | 0 | SHA `2b586357…29fc2`（11,887 B） | 逐字节 == candidate.c | **PASS** |

两条同时成立 ⇒ M0 确实是「V5 的专家分块 delta」与「T10 的量化复用 delta」的正交叠加，没有第三处改动。

## 3. 留下的规整 patch（可直接复用）

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `A/src/patches/normalized-t10.patch` | 2,398 | `e4c3dcbd133aef660f5b9f6220ac7b94b09a3975a2798746ab4ba49116347193` |
| `A/src/patches/normalized-p3.patch` | 2,157 | `cd59fc47b1a6f554055c2745824155a15eefc531c18cba437f0deaa9c41742cd` |
| `A/src/patches/dM.patch` | 2,540 | `eb70aa616c7c28a8b2d659c7c9d2917d4b49ff166556b5a07baaab5fb3d778f8` |
| `A/src/patches/dQ.patch` | 2,233 | `d9a600ffcdc0029c5c6003febb9ba9635352d7aff73bbba2d9c597693cebfedd` |

## 4. 必须记下的坑（对后续包有用）

1. 原件头部是 WSL 转义串（`"/mnt/d/\351\233…"`）或带 `#` 注释行，**不能** `patch -p1`/`git apply -p1` 直接吃；只保留 hunk 正文、换规整头。
2. 本机 git 默认 `core.autocrlf=true`，`git apply` 会把写出的文件变成 CRLF —— 首轮复现因此「内容逐行相同但字节不同」。必须显式 `-c core.autocrlf=false -c core.eol=lf`。这不是源的问题，是工具行尾的问题；planner 若在 WSL 里用 `patch(1)` 则不会踩。
3. 双差判据成立 ⇒ 按 profile §9 S7-SC2 的**文本分支**不触发 `COMBINE_INVALID`；但 SC2 的另一半（M0 冒烟逐位一致）**未做**，因此本包不能声明 `combine=OK`（冻结判据要求两者都成立）。

## 5. 未做

- M0 未经任何编译器（无 riscv64-unknown-elf-gcc），因此 `compiled_src_sha`、rom_bytes、`int8×int8→int32` 可结合性的运行级验证全部 NOT_RUN。
- A-F5（M0 数值合同一页论证）未写：它要求「代码摘录 + 逐位不变」的运行证据，缺运行即无证据，不写空论证。
