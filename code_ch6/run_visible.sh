#!/usr/bin/env bash
# Visible foreground runner. No automatic retries or economic evaluation.
set -euo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"
SCENARIO="${1:-}"
if [[ "$SCENARIO" != S2 && "$SCENARIO" != S3 ]]; then
  printf 'Usage: bash code_ch6/run_visible.sh S2|S3\n' >&2
  exit 2
fi
if [[ -n "${CH6_PYTHON:-}" ]]; then
  PYTHON_BIN="$CH6_PYTHON"
elif [[ -x /opt/anaconda3/envs/env_gurobi/bin/python ]]; then
  PYTHON_BIN=/opt/anaconda3/envs/env_gurobi/bin/python
else
  PYTHON_BIN=python
fi
mkdir -p outputs/logs/ch6
LOCK_DIR="outputs/logs/ch6/${SCENARIO}.visible.lock"
if ! mkdir "$LOCK_DIR" 2>/dev/null; then
  printf '已有终端启动锁：%s。先核实原进程是否结束，不要重复启动。\n' "$LOCK_DIR" >&2
  exit 3
fi
trap 'rm -f "$LOCK_DIR/pid"; rmdir "$LOCK_DIR"' EXIT
printf '%s\n' "$$" > "$LOCK_DIR/pid"
LOG_PATH="outputs/logs/ch6/${SCENARIO}_terminal_$(date +%Y%m%d_%H%M%S).log"
printf '场景：%s\n工作目录：%s\n解释器：%s\n日志：%s\n' "$SCENARIO" "$PROJECT_DIR" "$PYTHON_BIN" "$LOG_PATH"
printf '注意：此锁只防止本脚本重复运行；须另行确认没有直接启动的同场景进程。\n'
"$PYTHON_BIN" -u -m code_ch6.run_consortium --scenario "$SCENARIO" 2>&1 | tee "$LOG_PATH"
"$PYTHON_BIN" - "$SCENARIO" <<'PY'
import json,sys
from pathlib import Path
p=Path('outputs/results/ch6')/(sys.argv[1]+'_status.json')
s=json.loads(p.read_text())
print('最终状态：',json.dumps(s,ensure_ascii=False,indent=2),flush=True)
if not s.get('exports_complete') or s.get('SCED_status')!=2:
    raise SystemExit('本次尚未完成可用的SCED结果；请保留日志并处理求解状态。')
print('SCED导出完成；独立物理核验和收益评价仍须执行。',flush=True)
PY
