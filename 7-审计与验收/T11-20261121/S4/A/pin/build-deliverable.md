# S4-A · 交付件与测量件构建命令（一字不差）

    生成: 2026-11-22T20:14:26+08:00
    work_root(Windows): D:/RouteB-work/T11-20261121-S4      work_root(WSL): /mnt/d/RouteB-work/T11-20261121-S4
    编译: riscv64-unknown-elf-gcc 13.2.0（WSL Ubuntu-24.04），-ffp-contract=off -fno-fast-math，-O 等级不得改
    等大口径: T = 46228 B；锚点 norm；K = 96 B = 24 words；差分 136 B = 34 words
    交付件: 裸建 bios.bin（无填充）        测量件: 钉住到 T 的 pair kit（含填充）

## 0. 四个产物的身份

| 件 | 源码 | build id | rom_bytes | bios.bin sha256 | sim_rom.init sha256 |
|---|---|---|---:|---|---|
| 交付件（候选裸建） | src/V5_nano.c | A0 | 46132 | 125210f59af14f930acec3062b48bfde68f949963d0f8c5d964564ef5cab177b | 0ffa4842ef09b27c9fc1b526eb7b5b2a5370e4eeb37abd0c879e9d07a93f6ff9 |
| 对照（父版裸建） | src/combo_nano.c | C0 | 45996 | 026855f44d763dc68b8db1af2666a915f9da50cdc6d4427844bad39a1909f248 | 0deae0f18130690f2fa2db266c2038e515a97ea7b77c1ec1af094f974959ebbf |
| 测量件（候选） | src/V5_nano.c + pad | A-norm | 46228 | 6577c9d31f0df9ae8b684537a7c41a1a93eceb265138e892abb2d69b674959e9 | 04b903f878d276f4c059592a0eb50c82ccd984617b676dc8325c34b594e2ec9e |
| 测量件（父版） | src/combo_nano.c + pad | C-norm | 46228 | 5976ad616e975ffccb423b34f85f26be7352099367caca7e2e1a939835699388 | b42590db24a047d1e3b402bae07d340106a5e482697b51138d14ad02febff23f |

## 1. 环境与输入（缺一不可）

    # 1.1 运行时
    wsl -d Ubuntu-24.04 -u root -- bash -lc 'riscv64-unknown-elf-gcc --version | head -1'    # 13.2.0
    wsl -d Ubuntu-24.04 -u root -- bash -lc 'python3 -V'                                     # 3.12

    # 1.2 构建链与源码（从 S3 原样复制，不在原处改）
    #     chain/software  = litex/int/bios 预置对象（make 只重建 student_mini_native_nano.o 与 operator_scalar.o）
    #     chain/course    = course 树；chain/Makefile.course → software/bios/Makefile
    #     src/            = combo_nano.c(父版 232 行) / V5_nano.c(候选 248 行) / pristine_operator.c
    #     tools/          = s3_one.py(VARS 模板) / gen_init.py(bios.bin→sim_rom.init) / norm_console.py(原样执行) / s4a_build.py(本包唯一构建入口)

    # 1.3 课程镜像目录（只读；make 的 COURSE_NATIVE_IMAGE_DIR）
    #     /mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/8-本轮实验/nano-fixedrom-baseline-1794284177187099883/image

    # 1.4 运行目录（归档 Vsim aab301bb…39f224cf + 内存镜像 + modules/）
    #     /mnt/d/RouteB-work/T11-20261121-S2/preflight  →  全量复制到 D:/RouteB-work/T11-20261121-S4/preflight

## 2. 构建入口与 pad 规则

tools/s4a_build.py 是唯一构建入口，做五件事：复制 chain/software 与 course/ → 写 software/include/generated/variables.mak（s3_one.VARS）→ 复制 Makefile.course 为 bios/Makefile，写 course/software/student_mini_native_nano.c 与 operator_scalar.c → make -j8 COURSE_ROOT=… COURSE_NATIVE_IMAGE_DIR=… → gen_init.py 生成 sim_rom.init。

    --anchor <name>     在锚点函数体首行插入 __asm__(".rept 24 / .word 0x00000013 / .endr")   # K = 96 B
    --comp-words N      在 int mini_native_scalar_expert( 首行插入 (N-24) 个 word            # 差分 = N-24 个 word

pad 原语写死为 .rept N / .word 0x00000013（nop），插在函数体左花括号后的第一行；
K = min(compC, compA) = 96 B = 24 words 两侧同位同量；|compC - compA| = 136 B = 34 words 只打在父版一侧（尺寸变大的那一侧是候选的 expert）。

T 与 comp 的算式（E6：先裸建全部成员，再取 T）：

    bare(C0) = 45996 B      bare(A0) = 46132 B
    T = max(bare) + 96 = 46228 B          T % 4 = 0   （= 0，0 次调整）
    compC = T - bare(C0) = 232 B = 58 words
    compA = T - bare(A0) = 96 B = 24 words
    差分  = compC - compA = 136 B = 34 words

## 3. 交付件（裸建，无填充）

    cd D:/RouteB-work/T11-20261121-S4
    python3 tools/s4a_build.py --root D:/RouteB-work/T11-20261121-S4 --src 'src/V5_nano.c'    --bid A0
    python3 tools/s4a_build.py --root D:/RouteB-work/T11-20261121-S4 --src 'src/combo_nano.c' --bid C0

产物：build/A0/software/bios/bios.bin（46132 B，sha256 125210f59af14f930acec3062b48bfde68f949963d0f8c5d964564ef5cab177b）与 build/A0/sim_rom.init；
父版对照 C0 = 45996 B，sha256 026855f44d763dc68b8db1af2666a915f9da50cdc6d4427844bad39a1909f248。

## 4. 测量件（钉住到 T = 46228，父/候选成对）

    cd D:/RouteB-work/T11-20261121-S4
    python3 tools/s4a_build.py --root D:/RouteB-work/T11-20261121-S4 --src 'src/combo_nano.c' --bid C-norm --anchor norm --comp-words 58
    python3 tools/s4a_build.py --root D:/RouteB-work/T11-20261121-S4 --src 'src/V5_nano.c'    --bid A-norm --anchor norm --comp-words 24

    C-norm: bios.bin 5976ad616e975ffccb423b34f85f26be7352099367caca7e2e1a939835699388   sim_rom.init b42590db24a047d1e3b402bae07d340106a5e482697b51138d14ad02febff23f
    A-norm: bios.bin 6577c9d31f0df9ae8b684537a7c41a1a93eceb265138e892abb2d69b674959e9   sim_rom.init 04b903f878d276f4c059592a0eb50c82ccd984617b676dc8325c34b594e2ec9e

## 5. 运行（单 Vsim 串行，前后落 pgrep）

    # 5.1 造运行目录
    R=D:/RouteB-work/T11-20261121-S4/runs/<bid>; mkdir -p $R; cp -r D:/RouteB-work/T11-20261121-S4/preflight/. $R/
    cp D:/RouteB-work/T11-20261121-S4/build/<bid>/sim_rom.init $R/sim_rom.init

    # 5.2 12 题时用冷存副本覆盖内存镜像（本包 P2 绑定用；C 包 12 题同法）
    cp D:/RouteB-work/T11-20261121-S4/images/q00/sim_mem.init D:/RouteB-work/T11-20261121-S4/images/q00/sim_mem_1.init D:/RouteB-work/T11-20261121-S4/images/q00/sim_mem_2.init        D:/RouteB-work/T11-20261121-S4/images/q00/sim_mem_3.init D:/RouteB-work/T11-20261121-S4/images/q00/sim_mem_4.init D:/RouteB-work/T11-20261121-S4/images/q00/sim_sram.init $R/

    # 5.3 运行（完成判据：console 里出现 STUDENT_NATIVE_CPU_COMPLETE）
    pgrep -x -c Vsim > $R/pgrep_before.txt
    cd $R && ./Vsim < /dev/null > console.log 2>&1
    pgrep -x -c Vsim > $R/pgrep_after.txt

    # 5.4 归一化（norm_console.py 原样，前置 tr -d ''）
    tr -d '' < console.log | python3 -c 'import sys;sys.path.insert(0,"D:/RouteB-work/T11-20261121-S4/tools");from norm_console import norm;b,*_=norm(sys.stdin.read());sys.stdout.write(b)' > console.norm
    sha256sum console.norm > console.norm.digest

完成判据不得写死 count=5：12 题的 token 数逐题不同（Q00/Q01/Q02=4，Q09/Q10/Q11=5，Q03/Q04/Q05=7，Q06/Q07/Q08=11）；
单会话基准（preflight 镜像）为 count=5 p1=1 p2=4 p3=26，digest 1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8。

## 6. 复现判据（F2）

    pin/reproducibility.md：从 work_root/clean/ 干净复制，只用本文件第 3、4 节命令重建，比对上面 4 个 SHA 与实跑 session。

    注：钉住件的绝对水位含填充与取指落位代价，不可作为性能声明（见 pin/disclosure.md 第 4 节）。
