# 自己算的 SHA 与 manifest / profile 比对（node crypto sha256）

| 项 | 我算的 | 冻结值 | 一致 |
|---|---|---|---|
| src/candidate/student_mini_native_nano.c (16,141 B) | 8054299774836b01e247a03e80a81ce82c21436d35414147cfc6890444ad1d7a | manifest.source_sha256 | 是 |
| src/ctrl/student_mini_native_nano.c (12,413 B) | c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0 | manifest.ctrl_source_sha256 = 父版 M0 源 | 是 |
| src/candidate/candidate.diff (6,846 B, 91 行) | 01c87ae1cd363567991cf04515197be08f96c2b98cc4f45465fcde570410f677 | manifest.diff_sha256 | 是 |
| pkg/bin/M0/bios.elf | d467e36bf5742f77d4c0e4abc784861425a8679eb540dc416ed10410e4b97108 | profile `4 封存值 | 是 |
| pkg/bin/M0/bios.bin | 5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432 | profile `4 封存值 | 是 |
| pkg/bin/CTRL/bios.elf | f070ef4b9336eba9f8554bf43fcfed213902f868a34abea5f1c7ed5a1833e941 | B/build.md `4 | 是 |
| pkg/bin/CTRL/bios.bin | 5aa7a54dcdb66845f60668ebbcc54218fb7d1c0fd7ce344b8f4472fca7d26432 | 与 M0 逐字节相同 | 是（δ_layout=0 的成因） |
| pkg/bin/CAND/bios.elf | ebc7c05fd86595e70ccfe4ce1a8335ee5999294606df3695a00c29165442a472 | manifest binary_sha256 | 是 |
| pkg/bin/CAND/bios.bin | c47a4cf5d36f5c1f17d4ea4f0718f7d5ff390ec572d93ec14b9c430dfd3352a0 | manifest image_sha256 | 是 |
| pkg/bin/Vsim (11,848,488 B) | aab301bb8baa56545942c0e9188d1d26712fae494fbe7c81055d3fae39f224cf | profile `4 | 是 |
| M0-candidate/source/M0_combined_nano.c | c20ddd351584172293ea66ffab6a4b577c609b01653cbd4deb4a87e3f51284c0 | profile `4 父版源 | 是 |

frozen_evidence：28 条逐条复算，**0 条不符**；路径全部指向本次 E 下文件（非 S7 封存路径）。
frozen_evidence_count = 28 = 数组长度。
diff_lines：manifest 91；candidate.diff 实际 91 行（按 \n 切为 92 段，末段空）→ 一致。
B/bios-sha.csv：只有 1 行数据（CAND），无 M0/CTRL 两行 → 见问题清单 P4。
