#!/bin/sh
# bootstrap_project.sh — 调用同目录 bootstrap_project.ps1 生成项目骨架（需要 PowerShell）。
# 没有 PowerShell 时直接在 PowerShell 中运行 bootstrap_project.ps1。
set -eu
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if command -v powershell.exe >/dev/null 2>&1; then
  PS=powershell.exe
elif command -v pwsh >/dev/null 2>&1; then
  PS=pwsh
else
  echo "[FAIL] 未找到 PowerShell（powershell.exe/pwsh）。请在 PowerShell 中运行 bootstrap_project.ps1。" >&2
  exit 1
fi
PS1="$(cygpath -w "$SCRIPT_DIR/bootstrap_project.ps1" 2>/dev/null || echo "$SCRIPT_DIR/bootstrap_project.ps1")"
exec "$PS" -NoProfile -ExecutionPolicy Bypass -File "$PS1" "$@"
