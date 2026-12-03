# S6-A · A0 身份核对

生成: 2026-11-23T19:34+08:00（WSL Ubuntu-24.04 / root）
判定: **PASS**（V6 与冻结身份逐字节一致，未使用任何替代源码）

## 1. 核对命令（逐字）

    wsl -d Ubuntu-24.04 -u root -- bash -lc 'sha256sum "/mnt/d/RouteB-work/T11-20261121-S4/src/V6_nano.c" "/mnt/d/RouteB-work/T11-20261121-S4/src/V5_nano.c" "/mnt/d/RouteB-work/T11-20261121-S4/src/combo_nano.c" "/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S4/B/patches/0001-v6-down-integer-rne.patch"'

实际以脚本 `D:/RouteB-work/T11-20261121-S6/scripts/a0_identity.sh` 执行同一条命令（命令行里带中文路径会被 wsl.exe 的 UTF-16 传参打散，所以落成 UTF-8 脚本再 bash 执行，核对内容未改）。

## 2. 实测

| 文件 | 字节 | 实测 sha256 | 期望 | 结论 |
|---|---:|---|---|---|
| src/V6_nano.c | 12766 | `e5ddcad12a7e65d202f375c694b83855054cd16ccb98b6f296993780fbc91fbb` | e5ddcad…1fbb | **一致** |
| src/V5_nano.c | 11721 | `1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512` | 1f8ade4e…3512 | 一致 |
| src/combo_nano.c | 11195 | `b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b` | b3ccf5cb…225b | 一致 |
| S4/B/patches/0001-v6-down-integer-rne.patch | 2241 | `fd4e0af1ad86982eccc436a8fc9288af2562d84d4eed3ed6968f7a7e7b73df1a` | fd4e0af1…df1a | 一致 |

归档副本：`S6/A/src/V6_nano.c`（12766 B，sha256 `e5ddcad12a7e65d202f375c694b83855054cd16ccb98b6f296993780fbc91fbb`，与源文件逐字节相同）。

## 3. 第二重核对（可选，已做）

临时目录里复制 V5、打上 0001 patch、再与 V6 比对：

    T=$(mktemp -d); mkdir -p "$T/src"
    cp a/src/V5_nano.c "$T/src/V5_nano.c"; cp 0001-v6-down-integer-rne.patch "$T/p.patch"
    ( cd "$T" && patch -p1 < p.patch )

结果：patch 应用成功，产物 12766 B，sha256 = `e5ddcad12a7e65d202f375c694b83855054cd16ccb98b6f296993780fbc91fbb`，与 V6 逐字节相同 → **PATCH_EQUALS_V6**。
（用 `git apply` 会失败：该 patch 头是 `a/src/V5_nano.c → b/src/V6_nano.c`，git 按重命名处理并要求目标路径语义，报 `error: src/V6_nano.c: No such file or directory`；本机 git 也不支持 `--no-renames`。改用 patch(1) 后结论明确。这条只作旁证，判定不依赖它。）

## 4. 运行环境身份

| 项 | 值 |
|---|---|
| riscv64-unknown-elf-gcc | 13.2.0-11ubuntu1+12（WSL Ubuntu-24.04） |
| python3 | 3.12.3 |
| 归档 Vsim（a 根 preflight/Vsim） | 11848488 B，sha256 `aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf` |
| 归档 Vsim（b 根 preflight/Vsim） | 与 a 根逐字节相同（复制，未重建） |

## 5. 结论

V6 源码身份未被替换，后续构建与运行均基于冻结输入。未触发 `BLOCKED(identity)`。
