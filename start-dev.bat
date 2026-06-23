@echo off
setlocal

chcp 65001 >nul

set "ROOT=%~dp0"

echo ==========================================
echo 启动开发环境（前端 + 后端）
echo 项目根目录：%ROOT%
echo ==========================================

echo.
echo [1/2] 启动后端：FastAPI (Uvicorn) ...
start "backend-api" cmd /k "cd /d ""%ROOT%backend"" && .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo.
echo [2/2] 启动前端：Vite ...
start "frontend-web" cmd /k "cd /d ""%ROOT%frontend"" && npm run dev -- --host 127.0.0.1 --port 5173"

echo.
echo 已启动：
echo - 后端：http://127.0.0.1:8000/docs
echo - 前端：http://127.0.0.1:5173/
echo.
echo 关闭两个命令行窗口即可停止服务。
pause
