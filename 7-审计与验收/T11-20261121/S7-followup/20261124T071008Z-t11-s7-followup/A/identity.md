# S7F-A · identity（源码身份与父链复现）

判定：四源 SHA 与 profile 第 3 节逐字节相等；两条父链补丁从 combo 复现出 Q0/A0；M0 = combo + t10 + p3（双差）。

## 0. 四份源（本轮构建根内实算）

| member | 路径 | 字节 | SHA-256 | 与 profile 第 3 节相等 |
|---|---|---:|---|---|
| C0 | src/combo_nano.c | 11195 | b3ccf5cb4f48245a32cb0a37995ad2cfce868f5c0408cb9c0fc2764f6658225b | YES |
| Q0 | src/quant_nano.c | 11887 | 2b58635771f833644211980f0495c2548d31813aef9b74fb134c8c9762729fc2 | YES |
| A0 | src/V5_nano.c | 11721 | 1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512 | YES |
| M0 | src/combined_nano.c | 12413 | c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0 | YES |

## 1. 父链反打（git -c core.autocrlf=false -c core.eol=lf apply -p1）

补丁头是 a/nano.c 到 b/nano.c，故副本命名为 nano.c，在 out/identity/<tag>/ 下打（构建根内，不碰 S4）。

| 边 | apply rc | 得到 SHA | 期望 SHA | 逐字节相等 |
|---|---|---|---|---|
| combo + normalized-t10.patch -> Q0 | ok | 2b58635771f833644211980f0495c2548d31813aef9b74fb134c8c9762729fc2 | 2b58635771f833644211980f0495c2548d31813aef9b74fb134c8c9762729fc2 | YES |
| combo + normalized-p3.patch -> A0 | ok | 1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512 | 1f8ade4eadbb6009c466a695760062801c0de76627d696b760fcc12423883512 | YES |
| combo + normalized-t10.patch + normalized-p3.patch -> M0 | ok | c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0 | c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0 | YES |

补丁自身 SHA：
- normalized-t10.patch = e4c3dcbd133aef660f5b9f6220ac7b94b09a3975a2798746ab4ba49116347193
- normalized-p3.patch = cd59fc47b1a6f554055c2745824155a15eefc531c18cba437f0deaa9c41742cd

## 2. M0 双差判据

M0 不是第三个未知量：它 = combo 上依次打 t10（量化复用）与 p3（V5 weight-stationary）两个增量。
两边分别复现（Q0、A0）都逐字节相等，且 combo+t10+p3 与 M0 源逐字节相等，故双差成立：
delta(M0) 可分解为 delta(t10) 与 delta(p3)，这是 B 包 P3 可加性检验的前提。
