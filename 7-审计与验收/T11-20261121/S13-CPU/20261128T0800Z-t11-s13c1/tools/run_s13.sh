#!/usr/bin/env bash
# S13-B · 可执行测量协议（**未执行**；本包禁止仿真）
# usage: run_s13.sh <PKG_ROOT> <BID> <QS> <OUT_DIR>
#   PKG_ROOT  包根：含 bin/<BID>/bios.elf、bin/<BID>/bios.bin、tools/rom12.py、tools/run1.py、sim_mem*.init
#   BID       成员：M0 / CTRL / CAND（构建时已把对应源编进 bin/<BID>）
#   QS        逗号分隔题号，默认 02,06
#   OUT_DIR   本次输出根；**必须不存在**（脚本不覆盖任何已有目录）
#   --allow-missing-anchor  仅在**摸底**时允许跳过「没有封存锚点」的题的 digest 断言；
#                           **不得用于验收**（验收必须每题都有锚点；见 B/protocol.md §2.1）
# 行为：每题 单实例检查 -> 重生 ROM -> 跑 Vsim -> 抽 run.json 指标 -> **digest 锚点断言** -> 追加 CSV -> 再查单实例
# digest：三个成员（M0 / CTRL / CAND）都必须逐位等于封存锚点；不等即 exit 1（round1 修复 D2）
set -euo pipefail

# --allow-missing-anchor 是可选的**显式**开关，必须从位置参数里剥出来（其余参数仍按位置传）
ALLOW_MISSING=0
POS=()
for a in "$@"; do
  case "$a" in
    --allow-missing-anchor) ALLOW_MISSING=1 ;;   # 只允许用于摸底，不得用于验收
    *) POS+=("$a") ;;
  esac
done
set -- ${POS[@]+"${POS[@]}"}

PKG=${1:?usage: run_s13.sh <PKG_ROOT> <BID> <QS> <OUT_DIR> [--allow-missing-anchor]}
BID=${2:?usage: run_s13.sh <PKG_ROOT> <BID> <QS> <OUT_DIR> [--allow-missing-anchor]}
QS=${3:-02,06}
OUT=${4:?usage: run_s13.sh <PKG_ROOT> <BID> <QS> <OUT_DIR> [--allow-missing-anchor]}
CAP=${CAP:-180}

die(){ echo "[run_s13][FATAL] $*" >&2; exit 1; }

# 封存锚点 digest 表（**只抄封存值，不推算**）。来源逐题：
#   T11/S7-artifact12/20261124T095634Z-t11-s7-artifact12/A/runs/M0/q00..q11/run.json 的 "digest" 字段
# 12 题全部可静态抄到，故表内无空项；若将来扩题而没有封存值，anchor_of 返回空，
# 脚本会打印 ANCHOR_MISSING 并非零退出（除非显式 --allow-missing-anchor，那只能用于摸底）。
declare -A ANCHORS=(
  [q00]=b32cfaa817060a9f8135ce97cf63b9745d394ffd5f36ba5a0415ee263ba7a5b6
  [q01]=faf7a43557be8fc0a4efd1240caa3f59547d6884f4c983f9804ef406501c860c
  [q02]=324c7cb8d628421f31f6c4598013b6684e4be400ffb39fa9c23f6dcd9899f7b0
  [q03]=bb19729f2e93869f8f57056de133bf0478b0e035d32ca43911151c8a9a5796d5
  [q04]=1c1f52e5f0fc6bed5cc1562fc97ae4341039b2fd01bab7203ef71a58e5f061a3
  [q05]=0ca6d6f091244c4e74c83fba50d79acf2932494bd1b9aa50938f3957c70bfbac
  [q06]=88953f841b504d473bc17f6ce5648ef3d265a7e1e2c0abb02ad46230399428c0
  [q07]=d9c3b34efe828ba50b4c1443bbfc638ff7220b4a92e7aa5c71120438e6023119
  [q08]=57d5ba63ff45789e354b95e33ac6a4f33319e4c295c2acadc828b131ece438e2
  [q09]=c66bd521e1df022495e362c47531f645fef881abad5f54cf77b62705a014318e
  [q10]=80caa89102eb76f039b2fb15b10a6d99e0a032b2aa96a8ae97774978c9dc350c
  [q11]=c6bc4e13ea0eb5d2c5192464bc30dfe57095f4c9aa4bd36b35d725629682b734
)
anchor_of(){ printf '%s' "${ANCHORS[$1]:-}"; }

[ -d "$PKG" ]              || die "包根不存在: $PKG"
[ -f "$PKG/tools/rom12.py" ] || die "缺 $PKG/tools/rom12.py"
[ -f "$PKG/tools/run1.py" ]  || die "缺 $PKG/tools/run1.py"
[ -f "$PKG/bin/$BID/bios.elf" ] || die "缺 bin/$BID/bios.elf（先编译该成员）"
[ -f "$PKG/bin/$BID/bios.bin" ] || die "缺 bin/$BID/bios.bin"
if [ -e "$OUT" ]; then die "输出目录已存在，拒绝覆盖: $OUT"; fi
mkdir "$OUT" || die "建输出目录失败: $OUT"
CSV="$OUT/per-question.csv"
printf 'member,q,metric,value,unit,source_path\n' > "$CSV"

# 单实例：同一时刻只允许一个 Vsim（profile §6 第 6 条）
single_instance(){
  local n
  n=$(pgrep -x -c Vsim 2>/dev/null || true)
  n=${n:-0}
  [ "$n" = "0" ] || die "已有 Vsim 在跑（pgrep -x -c Vsim = $n），拒绝并发"
}

# 从 run.json 抽指标写 CSV：$1=题号(key) $2=run.json 路径
emit_row(){
  python3 - "$BID" "$1" "$CSV" "$2" <<'PY'
import json, sys
bid, q, csv, path = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
r = json.load(open(path, encoding='utf-8'))
rows = [
    ("session_cycles", r["cpu"]["cycles"], "cycles"),
    ("ttft_cycles", r["ttft"], "cycles"),
    ("decode_cycles_per_token", r["decode"], "cycles/token"),
    ("instructions", r["cpu"]["instructions"], "insn"),
    ("ibus_bytes", r["cpu"]["ibus_bytes"], "byte"),
    ("dbus_bytes", r["cpu"]["dbus_bytes"], "byte"),
    ("dma_bytes", r["cpu"]["dma_bytes"], "byte"),
    ("ops1", r["ops"]["1"], "cycles"),
    ("ops2", r["ops"]["2"], "cycles"),
    ("ops3", r["ops"]["3"], "cycles"),
    ("n_token", r["n_token"], "token"),
    ("digest", r["digest"], "sha256"),
    ("complete_line", r["complete_line"], "text"),
    ("pgrep_before", r["pgrep_before"], "count"),
    ("pgrep_after", r["pgrep_after"], "count"),
]
with open(csv, 'a', encoding='utf-8') as f:
    for m, v, u in rows:
        f.write("%s,%s,%s,%s,%s,%s\n" % (bid, q, m, v, u, path))
print("[run_s13] %s %s digest=%s session=%s" % (bid, q, r["digest"], r["cpu"]["cycles"]))
PY
}

echo "[run_s13] PKG=$PKG BID=$BID QS=$QS OUT=$OUT CAP=$CAP"
for q in $(printf '%s' "$QS" | tr ',' ' '); do
  qq=$(printf '%s' "$q" | sed 's/^q//')
  key="q$qq"
  echo "== $BID / $key =="
  single_instance

  # 1) 逐题重生 ROM（改写 imm=prompt_tokens，重算 CRC32，自校验；题面归档由 rom12.py 的 --arch 指定）
  mkdir -p "$OUT/rom"
  python3 "$PKG/tools/rom12.py" --root "$PKG" --bid "$BID" --questions "$qq" --out "$OUT/rom" \
    || die "ROM 重生失败: $key"

  # 2) 跑一次 Vsim（run1.py 内部自己做 pgrep 前后检查并写 run.json）
  single_instance
  python3 "$PKG/tools/run1.py" --root "$PKG" --bid "$BID" --q "$qq" \
    --out "$OUT/runs/$BID/$key" --rom "$OUT/rom/$key.init" --cap "$CAP" \
    || die "运行失败: $key（看 $OUT/runs/$BID/$key/console.log）"
  single_instance

  [ -f "$OUT/runs/$BID/$key/run.json" ] || die "缺 run.json: $OUT/runs/$BID/$key/run.json"
  # digest 锚点断言：对每个成员（M0 / CTRL / CAND）都做；不等即非零退出，不继续比较周期
  exp=$(anchor_of "$key")
  if [ -z "$exp" ]; then
    # 没有锚点 = 无法断言。默认**大声失败**，不许静默跳过（否则扩题时坏 digest 会漏过去）。
    if [ "$ALLOW_MISSING" = "1" ]; then
      echo "[run_s13][WARN] ANCHOR_MISSING q=$key（已给 --allow-missing-anchor：仅摸底，不得用于验收）" >&2
    else
      echo "[run_s13][FATAL] ANCHOR_MISSING q=$key：该题没有封存锚点，digest 无法断言" >&2
      echo "                 若只是摸底，请显式加 --allow-missing-anchor（不得用于验收，见 B/protocol.md §2.1）" >&2
      exit 1
    fi
  else
    got=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1],encoding="utf-8"))["digest"])' "$OUT/runs/$BID/$key/run.json")
    if [ "$got" != "$exp" ]; then
      echo "[run_s13][FATAL] digest 不符：成员=$BID 题=$key" >&2
      echo "                 期望=$exp" >&2
      echo "                 实际=$got" >&2
      echo "                 判据：digest 不等即判该成员无效，不得继续比较周期（B/protocol.md §3 第 1 条）" >&2
      exit 1
    fi
    echo "[run_s13] digest OK $BID/$key = $got"
  fi

  # 断言通过后才落 CSV 行（round3 · F2：断言失败时不许留残留行）
  emit_row "$key" "$OUT/runs/$BID/$key/run.json"
done

echo "[run_s13] 完成：$CSV"
echo "[run_s13] 判定按 B/protocol.md §3：先 digest 逐字对锚点，再比 Δ 与 δ_layout，单题回退 >5% 即退出"
