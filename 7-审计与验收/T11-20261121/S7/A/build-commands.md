# S7-A · build-commands（解封后照抄即可；本轮未执行）

    生成: 2026-11-23T22:05+08:00
    W(WSL) = /mnt/d/RouteB-work/T11-20261121-S7      W(Win) = D:/RouteB-work/T11-20261121-S7
    唯一构建入口: tools/s4a_build.py（照 S4/A/pin/build-deliverable.md §2/§3，只替换 --root/--src/--bid，不用 --anchor/--comp-words）

## 0. 建根（只读复制，不动 S4）

```bash
mkdir -p /mnt/d/RouteB-work/T11-20261121-S7
cd /mnt/d/RouteB-work/T11-20261121-S4
for d in chain course src tools images preflight; do cp -r "$d" /mnt/d/RouteB-work/T11-20261121-S7/; done
# 不复制 build/ runs/ out/ a2runs/ tester/ clean/
W=/mnt/d/RouteB-work/T11-20261121-S7
sha256sum $W/src/combo_nano.c $W/src/V5_nano.c \
  "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T10-20261121/A/candidate.c"
# 期望: b3ccf5cb…8225b / 1f8ade4e…83512 / 2b586357…29fc2（本轮已实测一致，见 identity.md）
cp "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T10-20261121/A/candidate.c" $W/src/quant_nano.c
cp "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7/A/src/combined_nano.c" $W/src/combined_nano.c
```

## 1. 四组裸建（A3）

```bash
cd $W
python3 tools/s4a_build.py --root D:/RouteB-work/T11-20261121-S7 --src 'src/combo_nano.c'    --bid C0
python3 tools/s4a_build.py --root D:/RouteB-work/T11-20261121-S7 --src 'src/quant_nano.c'    --bid Q0
python3 tools/s4a_build.py --root D:/RouteB-work/T11-20261121-S7 --src 'src/V5_nano.c'       --bid A0
python3 tools/s4a_build.py --root D:/RouteB-work/T11-20261121-S7 --src 'src/combined_nano.c' --bid M0

# 每建一次立刻取证（写 A/builds.csv 的一行）
for b in C0 Q0 A0 M0; do
  echo "== $b"
  stat -c %s build/$b/software/bios/bios.bin
  sha256sum build/$b/software/bios/bios.bin build/$b/sim_rom.init \
            build/$b/course/software/student_mini_native_nano.c
done
# 判据: 最后一行（编译进去的源）必须等于该成员声明的源 SHA；不等 → 立即停
```

## 2. 符号与反汇编取证（A4）

```bash
for b in C0 Q0 A0 M0; do
  riscv64-unknown-elf-nm -n -S build/$b/software/bios/bios.elf | awk '$4=="t"||$4=="T"' \
    > "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7/A/symbols-$b.csv"
  riscv64-unknown-elf-objdump -d build/$b/software/bios/bios.elf > build/$b/disasm.txt
done
# 四件事: quantize 在 student_mini_native_session 内的调用点数（C0/A0=6, Q0/M0=1）
#         matmul_q 是否存在（Q0/M0 有，C0/A0 无）
#         mini_native_scalar_expert 的 addr/size（A0/M0 应比 C0/Q0 大，S4 记 +136 B，本轮填实测）
#         热函数按地址排序（session/expert/matmul/matmul_q/quantize/norm/rope）
```

## 3. 逐题 ROM 绑定（A4；不跑仿真）

定位规则用 S4/A2/binding-recipe.md §1：在 `student_mini_native_session` 体内扫 4 字节对齐字，
`opcode==0x13 && funct3==0 && rs1==x0 && rd in {x11,x12} && imm==该题 prompt_tokens`，命中数必须恰为 2；
改成该题长度后重算尾部 CRC32；自校验不过即失败。12 题参数读 `images/qXX/manifest.json`（禁硬编码）。

```bash
python3 tools/a2_recipe.py --root $W --bid <C0|Q0|A0|M0> --out build/<bid>/rom   # 或按 a2_recipe.py 的 apply 逻辑逐题调用
# 判据: C0 的 12 份必须与 images/qXX/sim_rom.init 逐字节相同（12/12）；其余 3 成员 CRC 自校验 12/12
```

## 4. q02 冒烟（A5，单实例串行 4 次）

```bash
for b in C0 Q0 A0 M0; do
  R=$W/runs/$b-q02; rm -rf $R; mkdir -p $R
  cp -r $W/preflight/. $R/
  cp $W/build/$b/rom/q02.init $R/sim_rom.init
  cp $W/images/q02/sim_mem.init $W/images/q02/sim_mem_1.init $W/images/q02/sim_mem_2.init \
     $W/images/q02/sim_mem_3.init $W/images/q02/sim_mem_4.init $W/images/q02/sim_sram.init $R/
  pgrep -x -c Vsim > $R/pgrep_before.txt
  ( cd $R && ./Vsim < /dev/null > console.log 2>&1 ) &
  # 轮询 console.log 出现 STUDENT_NATIVE_CPU_COMPLETE 即 pkill -x Vsim
  pgrep -x -c Vsim > $R/pgrep_after.txt
  tr -d '\r' < $R/console.log | python3 -c 'import sys;sys.path.insert(0,"'$W'/tools");from norm_console import norm;b,*_=norm(sys.stdin.read());sys.stdout.write(b)' > $R/console.norm
  sha256sum $R/console.norm > $R/console.norm.digest
done
# 判据: 4/4 的 console.norm.digest == /mnt/d/RouteB-work/T11-20261121-S4/C/runs/q02/C/console.norm.digest
#       token 序列与 count=4 一并核；pgrep 前后都必须为 0/0
```

## 5. 产物清单

见 A/artifacts.csv（本轮实际存在的文件）与 A/builds.csv（本轮 4 行 NOT_RUN）。
