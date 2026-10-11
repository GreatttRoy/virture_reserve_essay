#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
printf '第六章可见终端运行入口\n请先确认没有同场景作业正在运行。\n请输入 S2 或 S3（直接回车退出）：'
read -r SCENARIO
if [[ -n "$SCENARIO" ]]; then
  bash code_ch6/run_visible.sh "$SCENARIO"
fi
printf '\n按回车关闭此窗口。'
read -r _
