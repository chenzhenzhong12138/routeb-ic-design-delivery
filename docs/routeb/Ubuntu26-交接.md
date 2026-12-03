# 从 Windows 交接到原生 Ubuntu 26

准备日期为 2026-11-19。当前 Windows 主机为 Lenovo 82WM。检测到 **aigo U351 USB，约 62.9 GB**，有 EFI 分区与约 61.8 GB 的 Linux 类型分区。Windows 没给它分配盘符，实际 Ubuntu 版本、根文件系统和剩余空间在启动后确认。

## 1. 从 U 盘进 Ubuntu

1. 在 Windows 保存文件，保持 U 盘插着，点 **重新启动**。开机出现 Lenovo 标志时按 **F12**，按键模式需要时用 **Fn+F12**。
2. 在一次性启动菜单选择标有 **UEFI** 的 aigo U351、USB HDD 或该 U 盘对应的 Ubuntu 项。若 F12 未进入菜单，可走 Windows **设置 → 系统 → 恢复 → 高级启动 → 立即重新启动 → 使用设备**，选择对应 USB。
3. 若只看到 Ubuntu 安装介质界面，选择 **Try Ubuntu / 试用 Ubuntu**，先确认有持久 Linux 工作盘；安装、擦除和分区都不是本次交接步骤。若 USB 启动失败，先记录菜单项和错误，再回 Windows。Windows 要求格式化这个 U 盘时取消。

## 2. 确认可持久工作的 Linux 位置

以下在 **Ubuntu 的 Bash 终端**逐段执行。记录实际版本和设备。

```bash
cat /etc/os-release
uname -m
lsblk -o NAME,TRAN,SIZE,FSTYPE,LABEL,PARTUUID,MOUNTPOINTS
findmnt -T / -o SOURCE,FSTYPE,OPTIONS
findmnt -T ~ -o SOURCE,FSTYPE,OPTIONS
df -hT ~
stat -fc %T /sys/fs/cgroup
```

推荐使用可写、可持久的 Linux 文件系统中的 `~/work`。如果家目录落在 Live 会话的临时 overlay/tmpfs，先选已存在的持久 Linux 盘和工作路径，再调整后文路径。U 盘可用空间以 `df` 为准，预留工具、EDA 检查点、日志与 ZIP 展开空间。后续大规模布线优先使用已有的 Linux SSD 工作区。

## 3. 只读取 Windows 的计划和课程文件

Windows 源目录是 `D:\BaiduNetdiskDownload\集成电路设计与分析-RouteB交付`。Windows 实测 D: 的 GPT 分区 UUID 是 `6a950b2f-99b7-445e-8c40-34a428d0cae9`（内部 NVMe 第 4 分区，约 592 GB）。对照上一步的 `lsblk` 再使用，避免误挂别的盘。如果 D: 已被桌面自动挂载，先从已存在的只读挂载读取，或在确认没有进程使用后通过桌面卸载该分区，再按下列步骤挂载。

```bash
(
  set -eu
  routeb_source_part=/dev/disk/by-partuuid/6a950b2f-99b7-445e-8c40-34a428d0cae9
  test -b "$routeb_source_part"
  sudo mkdir -p /mnt/routeb-source
  sudo mount -t ntfs3 -o ro "$routeb_source_part" /mnt/routeb-source
  findmnt --mountpoint /mnt/routeb-source -o SOURCE,FSTYPE,OPTIONS
)
```

若提示 BitLocker、hibernated、dirty 或无法挂载，保留错误原文并回 Windows 检查。BitLocker 状态在本次 Windows 会话无法读取。可将交接资料经已有可信网络或另一个可访问的数据盘转移。保留 Windows 和 U 盘的原分区。

确认已挂载且 `OPTIONS` 有 `ro`，再复制。下面的 `mkdir` 要求目标为新目录，重复执行时先查看现有目录或换新的目录名。

```bash
(
  set -eu
  routeb_windows='/mnt/routeb-source/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
  routeb_handoff=~/work/routeb-handoff-20261119
  findmnt -n --mountpoint /mnt/routeb-source -o OPTIONS | grep -Eq '(^|,)ro(,|$)'
  test -f "$routeb_windows/docs/routeb/Ubuntu26-交接.md"
  mkdir -p ~/work
  mkdir "$routeb_handoff"
  cp -a -- "$routeb_windows/docs" "$routeb_handoff/"
  printf '%s  %s\n' \
    '18cc6bb0a1bba3fa3af424a0c31c897481ee83ca2d220a9db3b027ef5477d5f6' \
    "$routeb_handoff/docs/routeb/课程要求快照.html" | sha256sum -c -
)
```

交接资料留在 `~/work/routeb-handoff-20261119`，实验源码留在下节的另一个目录。Windows 的旧实验可从只读挂载查阅。需要带入新实验的原始证据，逐项核查来源和 SHA 后放入独立的导入目录。

## 4. 从 Flora 固定提交建立 Ubuntu 工作区

确认 Bash、Git 和 Python 3 可用后执行。命令在新目录创建项目，不会拿 Windows 副本覆盖远端较新的成果，也不会推送 GitHub。若目录已经存在，先检查其状态和提交再继续。

```bash
(
  set -eu
  routeb_root=~/work/ic-routeb
  routeb_commit=28b520b37230624a37346721e19bd11ae398d977
  mkdir -p ~/work
  mkdir "$routeb_root"
  git -C "$routeb_root" init
  git -C "$routeb_root" remote add origin https://github.com/Flora0901123/ic-design-analysis-routeb.git
  git -C "$routeb_root" fetch --depth=1 origin "$routeb_commit"
  test "$(git -C "$routeb_root" rev-parse FETCH_HEAD)" = "$routeb_commit"
  git -C "$routeb_root" switch -c routeb/ubuntu26 FETCH_HEAD
  git -C "$routeb_root" log -1 --format='%h %s'
)
```

先做只读检查并记退出码。固定提交的上游审计和当前 Windows 副本的审计结果可能不同。

```bash
(
  set -u
  cd ~/work/ic-routeb || exit 1
  printf '%s\n' '检查冻结 golden：'
  printf '%s  %s\n' \
    'b96fc48dc57b6792203c39682dc08c51c65187f03c2e8f54444f32892858b974' \
    '6-源码引用/原始参考包/data/golden/vectors.jsonl' | sha256sum -c - || exit 1
  python3 -B audit_delivery.py
  routeb_audit_rc=$?
  printf 'audit_delivery.py exit=%s\n' "$routeb_audit_rc"
  exit "$routeb_audit_rc"
)
```

Flora 提交保留了 `6-源码引用/原始参考包`，根目录的 `student-mini-v1-cpu-gpu` 是生成的可写副本。锁定参考输入并确认空间后，第一轮可运行 `python3 -B initialize_workspace.py` 创建副本。该脚本遇到已有工作副本会保留它，继续前应核对其身份。审计失败保留原始信息。

若只取得 ZIP 收据，要另核对对应 ZIP 实体。11 月 14 日有两份不同的归档身份，验收快照 `4f01d04c…` 与复现验收冻结快照 `4ac61d5a…` 的 SHA 分属各自的收据。对应文件到手后先做完整 SHA、CRC 和载荷校验。

## 5. 新会话继续

1. 在 Ubuntu 端的 Codex 客户端或 CLI 打开 **`~/work/ic-routeb`**。如果已安装并能发现 Relay，直接使用 [首轮提示](接力工作流.md#ubuntu-26-的第一轮)。
2. 如果 Ubuntu 端尚未安装 Relay，从你自己的 [relay-workflow](https://github.com/chenzhenzhong12138/relay-workflow/tree/cf52f76859bfaa44afb8494bc94b028a15f252d1) 在单独目录 clone 并核对提交。在其目录先跑 `python3 scripts/install.py --client codex --scope project --project-root "$HOME/work/ic-routeb" --dry-run`，看清目标后用同一命令去掉 `--dry-run`，重新打开客户端。原有技能文件不同则按安装器报告处理。
3. 第一轮交付实际机型、版本、工具缺项和两端单个用例的运行证据。CPU/加速器和 GPU 工具按所选实现锁定，不直接执行依赖旧路径的安装或驱动脚本。若已启动长任务，保存当前检查点与写入者，换系统前确认任务状态。

返回 Windows 时从 Ubuntu 桌面正常关机，关机后拔掉 U 盘，或下次从一次性启动菜单选择 Windows Boot Manager。将 Linux 工作区的提交、Relay 交接文件及必要工件复制到新位置，可用 SHA 验收。保留旧 Windows 源目录。
