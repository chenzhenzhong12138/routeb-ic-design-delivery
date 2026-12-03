# S4-A · 再现性（F2）：干净复制重建

    生成: 2026-11-22T20:14:26+08:00
    首次构建根: D:/RouteB-work/T11-20261121-S4        干净复制根: D:/RouteB-work/T11-20261121-S4/clean
    判据（profile §7.1 F2）：① 重建产物 SHA 与首建相同；或 ② 字节不同时，重建件实跑 session 与受控件差 ≤ 0.1000 pp

## 0. 判定

    F2 = PASS（判据①：四个产物 SHA 与首次构建完全相同）

## 1. 干净复制做了什么

clean/ 只含源码与链条（chain/、course/、src/ 三个 .c、tools/ 四个脚本），**不含任何 build/runs 产物**；
重建只用 pin/build-deliverable.md 第 3、4 节的四条命令：

    python3 tools/s4a_build.py --root <clean> --src 'src/combo_nano.c' --bid C0
    python3 tools/s4a_build.py --root <clean> --src 'src/V5_nano.c'    --bid A0
    python3 tools/s4a_build.py --root <clean> --src 'src/combo_nano.c' --bid C-norm --anchor norm --comp-words 58
    python3 tools/s4a_build.py --root <clean> --src 'src/V5_nano.c'    --bid A-norm --anchor norm --comp-words 24

其中 comp-words 不是硬编码猜测，而是 clean 自己先裸建 C0/A0 得 45996/46132 B，
再按 T = 46228 算出的 58/24 words（E6 的顺序，与首次构建一致）。

## 2. 两次产物 SHA 对照

| 产物 | 首建 sha256 | 干净重建 sha256 | 判定 |
|---|---|---|---|
| C0 bios.bin | 026855f44d763dc6… | 026855f44d763dc6… | 相同 |
| A0 bios.bin | 125210f59af14f93… | 125210f59af14f93… | 相同 |
| C-norm bios.bin | 5976ad616e975ffc… | 5976ad616e975ffc… | 相同 |
| A-norm bios.bin | 6577c9d31f0df9ae… | 6577c9d31f0df9ae… | 相同 |
| A-norm sim_rom.init | 04b903f878d276f4… | 04b903f878d276f4… | 相同 |

## 3. 干净重建件的实跑（A-norm）

    build: clean/build/A-norm/sim_rom.init（sha 04b903f878d276f4c059592a0eb50c82ccd984617b676dc8325c34b594e2ec9e）
    console: clean/runs/A-norm/console.log
    CPU: {'status': 0, 'count': 5, 'cycles': 6923929, 'instructions': 3622557, 'ibus_bytes': 2904736, 'dbus_bytes': 878818, 'dma_bytes': 0}
    COMPLETE: {'count': '5', 'p1': '1', 'p2': '4', 'p3': '26'}
    digest: 1b815094d7fce43caca4acec1a4a9b62217a3218fa16c18ac015b2e3c868e7d8
    pgrep -x -c Vsim 前/后 = 0/0

| 件 | session（cycles） | pp vs X0 |
|---|---:|---:|
| 首建 A-norm | 6923929 | -3.6275 |
| 干净重建 A-norm | 6923929 | -3.6275 |

    差 = 0.0000 pp（阈值 0.1000 pp）：在阈值内

## 4. 结论

本包的钉住（pin）是**可再现的**：文档化命令从干净复制重建出逐字节相同的 bios.bin / sim_rom.init，
且重建件实跑 session 与受控件一致（差 0.0000 pp）。因此 S4-B / S4-C 可以放心用同一组命令与同一 T = 46228。
S4-SC4 未触发。
