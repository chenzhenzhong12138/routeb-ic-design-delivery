# S6-A · 实际执行的构建/运行/归一化命令（一字不差）

生成: 2026-11-23T19:41+08:00
WSL: Ubuntu-24.04 / root；work_root: /mnt/d/RouteB-work/T11-20261121-S6（= D:/RouteB-work/T11-20261121-S6）
说明：命令行里带中文绝对路径会被 wsl.exe 的 UTF-16 传参打散，故所有多行命令都落成 UTF-8 脚本（`D:/RouteB-work/T11-20261121-S6/scripts/*.sh`）后用 `bash <脚本>` 执行；脚本内容与下列命令逐字一致。

## A0 身份核对

    wsl -d Ubuntu-24.04 -u root -- bash /mnt/d/RouteB-work/T11-20261121-S6/scripts/a0_identity.sh

脚本内：

    sha256sum "$S4/src/V6_nano.c" "$S4/src/V5_nano.c" "$S4/src/combo_nano.c" "$PATCH"

## A1 建两个互不相干的构建根

    W=/mnt/d/RouteB-work/T11-20261121-S6
    S4=/mnt/d/RouteB-work/T11-20261121-S4
    DIRS="chain src tools preflight"; [ -d "$S4/course" ] && DIRS="$DIRS course"
    for r in a b; do
      if [ -e "$W/$r" ]; then echo "ABORT: $W/$r already exists"; exit 9; fi
      mkdir -p "$W/$r"; for d in $DIRS; do cp -a "$S4/$d" "$W/$r/"; done
    done
    for d in $DIRS; do diff -rq "$W/a/$d" "$W/b/$d"; done      # 期望无输出

相对任务书 A1 的唯一增补：`DIRS` 里加了 `course`。理由：`tools/s4a_build.py` 的 `build()` 会 `copytree(root + '/course', b + '/course')`，缺 `course` 直接构建失败；S4 的 root 下也有 `course`（14 个文件）。除此之外复制清单未变。

## A2 各构建一次（裸建，无填充）

    cd /mnt/d/RouteB-work/T11-20261121-S6/a && python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/a --src 'src/V6_nano.c' --bid B0a
    cd /mnt/d/RouteB-work/T11-20261121-S6/b && python3 tools/s4a_build.py --root /mnt/d/RouteB-work/T11-20261121-S6/b --src 'src/V6_nano.c' --bid B0b

（实际脚本里先 `mkdir -p "$W/{a,b}/out"` 再执行上面两行——脚本末尾要写 `out/build_B0?.json`，缺 `out/` 会 rc=1。）

**没有改任何构建脚本**：`tools/s4a_build.py` 是 S4 版本的逐字节副本，sha256 `3f5561972f03663c8b2181d604089566593cb238c794e2ce21746f435ebbbdea`；其 `IMG` 常量仍指课程镜像目录（只读），没有写死 S4 的 root。
辅助工具（同为逐字节副本）：`tools/norm_console.py` `873dba0fa71c8dc6885fdc8829bea137d9181e2259fc0c5707a7294d6f407de0`、`tools/gen_init.py` `c50f1e0c31b1d622199275cab3587b469ec7bed5d77b93393da38a6369b78eba`、`tools/s3_one.py` `8c7be421b4f6f88692f8598b31109cd2724e4d448f0cb8b34ee171ee69c3da84`。

## A3 四次串行运行

模板复制：`cp S4/A2/test/evidence/scripts/run_one.sh $W/a/tools/s6_run_one.sh`（并复制同样一份到 b 根，供 b 根的 norm_console 路径解析；两份 sha256 相同 `e3c907ef62e9f7a77c9072b51ac8ca74b90dd56d550de72c5d374cc7278d71ee`）。

    wsl -d Ubuntu-24.04 -u root -- bash /mnt/d/RouteB-work/T11-20261121-S6/a/tools/s6_run_one.sh

相对模板只改三处（其余函数体、循环/终止/归一化三段原样）：

1. `W=` 由 `/mnt/d/RouteB-work/T11-20261121-S4` 改为 `/mnt/d/RouteB-work/T11-20261121-S6`；
2. `run_one()` 增加第 2、3 个参数（root、bid），运行目录改 `d=$W/$r/s6runs/$name`，`rom` 改为 `cp "$W/$r/build/$bid/sim_rom.init" "$d/sim_rom.init"`（不再用 `memq` 覆盖内存镜像，本包单会话用 preflight 自带镜像）；
3. 循环调用行改为 `run_one a-r1 a B0a` / `run_one a-r2 a B0a` / `run_one a-r3 a B0a` / `run_one b-r1 b B0b`（串行）。

另加两处只记录、不改行为的观测：运行前若 `pgrep_before != 0` 直接 `return 9`（E5 防护）；运行后把 `console.log / console.norm / console.norm.digest` 复制到交付树 `S6/A/runs/<run_id>/`。

归一化（模板原样，前置 `tr -d "\r"`）：

    tr -d "\r" < console.log | python3 -c "import sys;sys.path.insert(0,'$W/$r/tools');from norm_console import norm;b,*_=norm(sys.stdin.read());sys.stdout.write(b)" > console.norm
    dg=$(sha256sum console.norm | cut -d' ' -f1)

## A4 符号表

    riscv64-unknown-elf-nm -n -S /mnt/d/RouteB-work/T11-20261121-S6/a/build/B0a/software/bios/bios.elf | awk '$3=="t"||$3=="T"{printf "%s,0x%s,0x%s\n",$4,$1,$2}'

生成 `symbols-v6.csv`（135 条，表头 `name,addr_hex,size_hex`）。

## 未执行的命令（防止误读）

本包没有执行任何 synth / place / route / STA，没有调用 `make` 以外的物理工具，没有重建 `Vsim`，没有在交付树内跑构建。
