# A/script-validation/single-instance.md（r1 重写）

生成时间 2026-11-26T11:48:24+08:00。本表按起始时间升序排列（不是 tag 字典序）。

判据（profile 变更 4 / tester P2）：相邻两段 start >= 前段 end 才算通过；overlaps 必须为 0，strictly_serial 必须为 true。

## 1. 运行时间线

| # | arm | program | pid | start | end | hosttime_s | cycles | ps_during_lines |
|---:|---|---|---:|---|---|---:|---:|---:|
| 1 | q02_port1_r1 | port1_q02 | 31782 | 2026-11-26T11:08:25+08:00 | 2026-11-26T11:09:10+08:00 | 44.66 | 5007746 | 5 |
| 2 | q02_port1_r2 | port1_q02 | 31904 | 2026-11-26T11:09:11+08:00 | 2026-11-26T11:09:51+08:00 | 39.37 | 5007746 | 5 |
| 3 | q06_port1_r1 | port1_q06 | 31975 | 2026-11-26T11:09:52+08:00 | 2026-11-26T11:12:12+08:00 | 140.56 | 17451278 | 5 |
| 4 | q02_port_r1 | port_q02 | 32061 | 2026-11-26T11:12:13+08:00 | 2026-11-26T11:12:58+08:00 | 43.97 | 5096153 | 2 |
| 5 | q06_port_r1 | port_q06 | 32132 | 2026-11-26T11:12:59+08:00 | 2026-11-26T11:15:18+08:00 | 139.60 | 17630449 | 2 |
| 6 | q02_attr3 | attr3_q02 | 32200 | 2026-11-26T11:15:20+08:00 | 2026-11-26T11:16:06+08:00 | 46.67 | 5335625 | 5 |
| 7 | q06_attr3 | attr3_q06 | 32268 | 2026-11-26T11:16:07+08:00 | 2026-11-26T11:18:52+08:00 | 164.23 | 18395821 | 5 |
| 8 | port1_q02_libs | port1_q02 | 32638 | 2026-11-26T11:43:07+08:00 | 2026-11-26T11:43:56+08:00 | 49.46 | 5007746 | 5 |

overlaps = 0，strictly_serial = true（判据：后段 start >= 前段 end；上表已按 start 升序，可逐行目视核对）。

## 2. ps-during 快照：如实标注

| arm | 当时脚本用的 ps_cmd | ps-during 行数 | 说明 |
|---|---|---:|---|
| q02_port1_r1 | ps -eo pid,etimes,args | grep -E '(^|/)(port1_q[0-9]+|port2_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)|(^ | 5 | 运行中快照有真实匹配行 |
| q02_port1_r2 | ps -eo pid,etimes,args | grep -E '(^|/)(port1_q[0-9]+|port2_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)|(^ | 5 | 运行中快照有真实匹配行 |
| q06_port1_r1 | ps -eo pid,etimes,args | grep -E '(^|/)(port1_q[0-9]+|port2_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)|(^ | 5 | 运行中快照有真实匹配行 |
| q02_port_r1 | ps -eo pid,etimes,args | grep -E '(^|/)(port1_q[0-9]+|port2_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)|(^ | 2 | ps-during 为空：round 0 的 PATS 漏了 port_q[0-9]+（tester P2 / E6）；本行不补录、不伪造，该段与其他段的重叠结论由 start/end 时间戳 + hosttime 支撑 |
| q06_port_r1 | ps -eo pid,etimes,args | grep -E '(^|/)(port1_q[0-9]+|port2_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)|(^ | 2 | ps-during 为空：round 0 的 PATS 漏了 port_q[0-9]+（tester P2 / E6）；本行不补录、不伪造，该段与其他段的重叠结论由 start/end 时间戳 + hosttime 支撑 |
| q02_attr3 | ps -eo pid,etimes,args | grep -E '(^|/)(port1_q[0-9]+|port2_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)|(^ | 5 | 运行中快照有真实匹配行 |
| q06_attr3 | ps -eo pid,etimes,args | grep -E '(^|/)(port1_q[0-9]+|port2_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0-9_]+)( |$)|(^ | 5 | 运行中快照有真实匹配行 |
| port1_q02_libs | ps -eo pid,etimes,args | grep -E '(^|/)(port1_q[0-9]+|port2_q[0-9]+|port_q[0-9]+|attr3_q[0-9]+|probe_[A-Za-z0- | 5 | r1 实测：新 PATS 含 port_q[0-9]+，运行中快照有 3 条真实匹配行（见第 3、4 节） |

## 3. 原始 ps 输出（运行中抓取，逐 arm 原样）

### q02_port1_r1（pid=31782）

```
  31782       4 /usr/bin/time -f %e -o hosttime.txt timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
  31783       4 timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
  31784       3 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
end=2026-11-26T11:09:10+08:00
rc=0
```

### q02_port1_r2（pid=31904）

```
  31904       4 /usr/bin/time -f %e -o hosttime.txt timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
  31905       4 timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
  31906       4 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
end=2026-11-26T11:09:51+08:00
rc=0
```

### q06_port1_r1（pid=31975）

```
  31975       4 /usr/bin/time -f %e -o hosttime.txt timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q06 /home/czz/t10/img/q06/image.bin
  31976       4 timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q06 /home/czz/t10/img/q06/image.bin
  31977       3 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q06 /home/czz/t10/img/q06/image.bin
end=2026-11-26T11:12:12+08:00
rc=0
```

### q02_port_r1（pid=32061）

```
end=2026-11-26T11:12:58+08:00
rc=0
```

### q06_port_r1（pid=32132）

```
end=2026-11-26T11:15:18+08:00
rc=0
```

### q02_attr3（pid=32200）

```
  32200       4 /usr/bin/time -f %e -o hosttime.txt timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/attr3_q02 /home/czz/t10/img/q02/image.bin
  32201       4 timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/attr3_q02 /home/czz/t10/img/q02/image.bin
  32202       3 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/attr3_q02 /home/czz/t10/img/q02/image.bin
end=2026-11-26T11:16:06+08:00
rc=0
```

### q06_attr3（pid=32268）

```
  32268       4 /usr/bin/time -f %e -o hosttime.txt timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/attr3_q06 /home/czz/t10/img/q06/image.bin
  32269       4 timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/attr3_q06 /home/czz/t10/img/q06/image.bin
  32270       3 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/attr3_q06 /home/czz/t10/img/q06/image.bin
end=2026-11-26T11:18:52+08:00
rc=0
```

### port1_q02_libs（pid=32638）

```
  32638       4 /usr/bin/time -f %e -o hosttime.txt timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
  32639       3 timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
  32640       3 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
end=2026-11-26T11:43:56+08:00
rc=0
```

## 4. 同一时刻只有一个 native_nano 的独立证据

r1 实测 arm port1_q02_libs 的运行中快照（同一个 PATS，含 native_nano 分支）：

```
  32638       4 /usr/bin/time -f %e -o hosttime.txt timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
  32639       3 timeout 1800 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
  32640       3 /mnt/d/RouteB-work/T11-S10-GPU-20261126T025123Z-t11-s10-gpu/gpu/bin/port1_q02 /home/czz/t10/img/q02/image.bin
end=2026-11-26T11:43:56+08:00
rc=0
```

该快照里只有 1 个用户程序（pid=32638 及 /usr/bin/time、timeout 两层包装），无第二个 native_nano。
其余 7 段由 start/end 严格相接（overlaps=0）保证同一时刻只有一段在跑。

## 5. 结论

- overlaps = 0、strictly_serial = true → E6 单实例串行成立；
- 两个 arm（q02_port_r1、q06_port_r1）的 ps-during 为空是 round 0 脚本正则漏项，已在 gpurun-s10.sh 补 port_q[0-9]+，并在 r1 的 port1_q02_libs 上实测到真实匹配行；
- 未补录、未伪造任何 ps 行。
