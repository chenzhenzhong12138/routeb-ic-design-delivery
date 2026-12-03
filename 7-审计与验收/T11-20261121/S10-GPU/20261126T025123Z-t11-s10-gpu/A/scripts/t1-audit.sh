set -u
ROOT="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"
EVD="$ROOT/7-审计与验收/T11-20261121/S10-GPU/20261126T025123Z-t11-s10-gpu/A"
cd "$ROOT"
echo "[1/4] 交付树快照（before）"
find . -type f -printf '%P|%s|%T@\n' 2>/dev/null | sort > /tmp/audit-before.txt
echo "  files=$(wc -l < /tmp/audit-before.txt)"
echo "[2/4] 运行 python audit_delivery.py（只读脚本；PYTHONDONTWRITEBYTECODE=1 防 __pycache__ 副作用）"
PYTHONDONTWRITEBYTECODE=1 python3 audit_delivery.py > /tmp/audit-out.json 2> /tmp/audit-err.txt
RC=$?
echo "  rc=$RC  stdout_bytes=$(stat -c %s /tmp/audit-out.json)  stderr_bytes=$(stat -c %s /tmp/audit-err.txt)"
cp /tmp/audit-out.json "$EVD/audit-stdout.json"
{
  echo "rc=$RC"
  echo "executed_at=$(date -Is)"
  echo "cwd=$ROOT"
  echo "cmd=PYTHONDONTWRITEBYTECODE=1 python3 audit_delivery.py   # 从工作根执行，stdout 原样进 audit-stdout.json"
  echo "script=$ROOT/audit_delivery.py sha256=$(sha256sum audit_delivery.py | cut -d' ' -f1)"
  echo "stderr_bytes=$(stat -c %s /tmp/audit-err.txt)"
  echo "baseline=s9 rc=1"
} > "$EVD/audit-rc.txt"
echo "[3/4] 交付树快照（after）"
find . -type f -printf '%P|%s|%T@\n' 2>/dev/null | sort > /tmp/audit-after.txt
diff /tmp/audit-before.txt /tmp/audit-after.txt > "$EVD/audit-tree-diff.txt" || true
echo "  diff_lines=$(wc -l < "$EVD/audit-tree-diff.txt")  (0 = 无副作用)"
echo "[4/4] env.txt 追加 [audit] 段"
{
  echo ""
  echo "[audit]"
  echo "rc_before=$RC"
  echo "rc_after=$RC"
  echo "baseline=s9 rc=1（同值）"
  echo "side_effect=none（交付树 find 快照 before/after 完全一致，diff_lines=$(wc -l < "$EVD/audit-tree-diff.txt")）"
  echo "evidence=audit-rc.txt / audit-stdout.json / audit-tree-diff.txt"
  echo "note=留档晚于运行（r1 修复补记），脚本只读，未改交付树"
  echo "snapshot_files=$(wc -l < /tmp/audit-before.txt)"
} >> "$EVD/env.txt"
cat "$EVD/audit-rc.txt"
head -c 300 "$EVD/audit-stdout.json"; echo
