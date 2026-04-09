#!/usr/bin/env bash
# 一键启动：后端（后台）+ 前端（前台，Ctrl+C 会结束本脚本并尝试结束后端）
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

BACK_PID=""

cleanup() {
  if [[ -n "$BACK_PID" ]] && kill -0 "$BACK_PID" 2>/dev/null; then
    kill "$BACK_PID" 2>/dev/null || true
    wait "$BACK_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

# Python：优先使用 backend/venv
PYTHON=""
if [[ -x "$ROOT/backend/venv/bin/python" ]]; then
  PYTHON="$ROOT/backend/venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
  PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON="python"
else
  echo "错误：未找到 python3/python，请先安装 Python 或在 backend 下创建 venv 并安装依赖。"
  exit 1
fi

if [[ ! -d "$ROOT/frontend/node_modules" ]]; then
  echo "正在安装前端依赖（npm install）..."
  (cd "$ROOT/frontend" && npm install)
fi

echo "启动后端 http://0.0.0.0:8000 ..."
(cd "$ROOT/backend" && exec "$PYTHON" main.py) &
BACK_PID=$!

sleep 1

echo "启动前端 http://localhost:5173 ..."
echo "按 Ctrl+C 可停止前端；脚本退出时会结束后端进程。"
echo ""

cd "$ROOT/frontend"
exec npm run dev
