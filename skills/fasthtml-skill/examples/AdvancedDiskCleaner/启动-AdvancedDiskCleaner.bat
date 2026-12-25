@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set "PYTHONUTF8=1"
set "VENV=%~dp0..\.venv"
set "PY=%VENV%\Scripts\python.exe"
if not exist "%PY%" (
    echo [错误] 共享 venv 缺失
    echo 请先运行: python scripts\sync_upstream.py --ensure
    pause & exit /b 1
)
REM 依赖自检：缺失则自动安装（Aliyun 镜像）
"%PY%" "%~dp0..\check_deps.py" AdvancedDiskCleaner
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause & exit /b 1
)
echo ========================================
echo  AdvancedDiskCleaner  http://127.0.0.1:5000
echo  关闭此窗口即停止服务
echo ========================================
set "PORT=5000"
start "" /min "%PY%" "%~dp0..\..\scripts\open_when_ready.py" "http://127.0.0.1:5000" 90
"%PY%" -m uvicorn app:app --host 127.0.0.1 --port 5000
if errorlevel 1 pause
