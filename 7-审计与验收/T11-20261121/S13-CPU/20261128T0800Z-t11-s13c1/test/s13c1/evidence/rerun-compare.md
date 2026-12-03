# rerun 复现性对比（CAND q02）

命令（逐字）：
wsl -d Ubuntu-24.04 -- bash -lc "cd '/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付' ; bash '7-审计与验收/relay-runs/20261127T235600Z-s13-cpu-r2/tools/run_s13.sh' '/mnt/d/.../20261128T0800Z-t11-s13c1/pkg' CAND 02 '/mnt/d/.../20261128T0800Z-t11-s13c1/test/s13c1/rerun'"

pgrep_before="0"  pgrep_after="0"  complete=true  timeout=false  pid=508

| 项 | 证据记录 C/runs/CAND | 本轮 rerun | 相同 |
|---|---|---|---|
| digest | 324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0 | 324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0 | 是 |
| tokens | [23,52,109,4] | [23,52,109,4] | 是 |
| n_hidden | 64 | 64 | 是 |
| n_logits | 1024 | 1024 | 是 |
| ttft | 1311054 | 1311054 | 是 |
| decode | 459481.3333333333 | 459481.3333333333 | 是 |
| session(cpu.cycles) | 2689727 | 2689727 | 是 |
| instructions | 1544881 | 1544881 | 是 |
| ibus_bytes | 748608 | 748608 | 是 |
| dbus_bytes | 419796 | 419796 | 是 |
| ops1/2/3 | 78933/87115/495534 | 78933/87115/495534 | 是 |
| complete_line | STUDENT_NATIVE_CPU_COMPLETE count=4 p1=1 p2=3 p3=14 | STUDENT_NATIVE_CPU_COMPLETE count=4 p1=1 p2=3 p3=14 | 是 |

逐项相同 = true

附带复核：rerun 的 CAND bios.bin sha256 = c47a4cf5d36f5c1f17d4ea4f0718f7d5ff390ec572d93ec14b9c430dfd3352a0（manifest 冻结值 c47a4cf5d36f5c1f17d4ea4f0718f7d5ff390ec572d93ec14b9c430dfd3352a0）
rerun 的 ROM init sha256 = c3792b084896736f8ef88a739f3e597ab50e0754b5ac41edc16ee8ef74b837c5（manifest 冻结值 c3792b084896736f8ef88a739f3e597ab50e0754b5ac41edc16ee8ef74b837c5）
console.norm.digest 文件内容 = 324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0

第一次尝试（记为 attempt1，已 mv 到 rerun.attempt1-partial 保留，未删除）：因我把 PKG 传成相对路径，run1.py 第 79 行用 `%s/tools/norm_console.py` 拼相对脚本路径、cwd 已切到输出目录，norm_console.py 未产出 digest，run1.py 第 81 行读文件抛异常 → run_s13.sh 以非零退出（SCRIPT_FAIL）。失效原因是调用方路径写法，不是候选问题；改用 manifest run_command 的绝对包根后一次通过。