# A/build-commands.md · 20 分钟重建四版产物并核对 SHA

    适用：任何一台有 WSL2 + Ubuntu-24.04 + riscv64-unknown-elf-gcc 13.2.0 的机器
    前提：只读拷贝源 D:/RouteB-work/T11-20261121-S4/ 与归档 Vsim 在位；交付树只读
    产物：全部落在构建根 D:/RouteB-work/T11-S7-followup-20261124T071008Z-t11-s7-followup/，一个字节都不进交付树

## 0. 复制与两个派生源

    WR=/mnt/d/RouteB-work/T11-S7-followup-20261124T071008Z-t11-s7-followup
    S=/mnt/d/RouteB-work/T11-20261121-S4
    DL="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
    mkdir -p "$WR" && for d in chain course src tools images preflight; do cp -r "$S/$d" "$WR/"; done
    # 清理 tools/__pycache__（profile 第 8 节第 9 条显式允许的唯一删除类别；
    #   只针对该目录，不得用任何通配/递归删除命令波及别的路径）
    cp "$DL/7-审计与验收/T10-20261121/A/candidate.c"            "$WR/src/quant_nano.c"
    cp "$DL/7-审计与验收/T11-20261121/S7/A/src/combined_nano.c" "$WR/src/combined_nano.c"
    chmod +x "$WR/preflight/Vsim"                        # 归档 Vsim 原样，禁止重建

## 1. 先复核四个源（不等就停，SF-SC1）

    sha256sum "$WR/src/combo_nano.c" "$WR/src/quant_nano.c" "$WR/src/V5_nano.c" "$WR/src/combined_nano.c"

    C0 b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b  11,195 B
    Q0 2b58635771f833644211980f0495c2548d31813aef9b74fb134c8c9762729fc2  11,887 B
    A0 1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512  11,721 B
    M0 c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0  12,413 B

## 2. 四版裸建（一次一条，串行；实测每条约 17 s）

    cd "$WR"
    python3 tools/build4.py --root "$WR" --src 'src/combo_nano.c'    --bid C0
    python3 tools/build4.py --root "$WR" --src 'src/quant_nano.c'    --bid Q0
    python3 tools/build4.py --root "$WR" --src 'src/V5_nano.c'       --bid A0
    python3 tools/build4.py --root "$WR" --src 'src/combined_nano.c' --bid M0

每条打印一行 JSON（rom_bytes / bios_sha256 / init_sha256 / compiled_src_sha / od_removed_count / n_sym），
应与 `A/builds.csv` 逐字段相等。实测：

| bid | rom_bytes | bios_sha256（前 12） | n_sym | od_removed |
|---|---:|---|---:|---:|
| C0 | 45,996 | 026855f44d76 | 204 | 39 |
| Q0 | 46,196 | f19bdb6352b4 | 206 | 39 |
| A0 | 46,132 | 125210f59af1 | 204 | 39 |
| M0 | 46,332 | 5aa7a54dcdb6 | 206 | 39 |

完整 SHA 见 `A/builds.csv`；`.o/.d` 逐条文件名见 `A/od-removed.csv`（每版 39 个，全部在 `build/<bid>/software/bios/` 内）。

## 3. 逐题 ROM（先 q02/q06）

    for b in C0 Q0 A0 M0; do python3 tools/rom12.py --root "$WR" --bid $b --questions 02,06 --out "build/$b/rom"; done
    for b in C0 Q0 A0 M0; do for q in q02 q06; do cmp -s "build/$b/rom/$q.init" "images/$q/sim_rom.init" && echo "$b $q ARCH_EQUAL"; done; done

期望：C0 两题 `ARCH_EQUAL`（C0 是父版，改 2 个立即数 + CRC 后应逐字节等于归档 rom）；Q0/A0/M0 应 `ARCH_DIFF`。
实测正是这样（见 `A/bind.csv` 的 arch_equal 列）。

## 4. 四版 q02 冒烟（单实例串行）

    for b in C0 Q0 A0 M0; do python3 tools/run1.py --root "$WR" --bid $b --q 02 --out "runs/$b-q02"; done
    for b in C0 Q0 A0 M0; do cat "runs/$b-q02/console.norm.digest"; done

期望四条都等于 `324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0`（q02 归档 digest）。
run1.py 自己 setsid 起 Vsim、记 PID、出现 `STUDENT_NATIVE_CPU_COMPLETE` 即 killpg 自己那一个，前后落 pgrep。

## 5. 一键出证据（可选）

    python3 tools/evidence.py        # 重写 A/ 下 identity.md / builds.csv / symbols-*.csv / bind.csv / smoke.csv / disasm.md

## 6. 失败排查顺序

1. `compiled_src_sha` 与源 SHA 不等 → 源被改写或 pad 文本没落盘（build4.py 先 assert 再 make）。
2. `n_sym` ≤100 或热函数缺失 → nm 解析列错了（务必取第 3 列 type、第 4 列 name）。
3. ROM 自校验失败 → 立即数命中数不是 2，或 session 符号范围变了。
4. digest 不等 → 先看 `n_token / n_hidden / n_logits` 是否 4/64/1024；空输出不许用 digest 交差。
