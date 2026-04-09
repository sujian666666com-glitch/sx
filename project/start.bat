@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

cd /d "%~dp0"
set "ROOT=%cd%"

set "PYTHON_CMD="
if exist "%ROOT%\backend\venv\Scripts\python.exe" (
  set "PYTHON_CMD=%ROOT%\backend\venv\Scripts\python.exe"
) else (
  where python >nul 2>&1 && set "PYTHON_CMD=python"
)
if not defined PYTHON_CMD (
  echo 错误：未找到 Python。请先安装 Python 或在 backend 下创建 venv 并执行 pip install -r requirements.txt
  pause
  exit /b 1
)

if not exist "%ROOT%\frontend\node_modules" (
  echo 正在安装前端依赖 npm install ...
  pushd "%ROOT%\frontend"
  call npm install
  if errorlevel 1 (
    echo npm install 失败
    popd
    pause
    exit /b 1
  )
  popd
)

echo 启动后端 http://0.0.0.0:8000 （新窗口）...
start "OMR-Backend" cmd /k cd /d "%ROOT%\backend" ^&^& "%PYTHON_CMD%" main.py

timeout /t 2 /nobreak >nul

echo 启动前端 http://localhost:5173 ...
echo 关闭本窗口可停止前端；请关闭标题为 OMR-Backend 的窗口以停止后端。
echo.

cd /d "%ROOT%\frontend"
call npm run dev

endlocal
