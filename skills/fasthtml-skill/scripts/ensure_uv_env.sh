#!/bin/sh
# ensure_uv_env.sh — 调用同目录 ensure_uv_env.ps1（需要 PowerShell）。
# 没有 PowerShell 时直接在 PowerShell 中运行 ensure_uv_env.ps1。
set -eu
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if command -v powershell.exe >/dev/null 2>&1; then
  PS=powershell.exe
elif command -v pwsh >/dev/null 2>&1; then
  PS=pwsh
else
  echo "[FAIL] 未找到 PowerShell（powershell.exe/pwsh）。请在 PowerShell 中运行 ensure_uv_env.ps1。" >&2
  exit 1
fi
exec "$PS" -NoProfile -ExecutionPolicy Bypass -File "$SCRIPT_DIR/ensure_uv_env.ps1" "$@"
