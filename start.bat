@echo off
echo 正在启动服务...
echo.

cd /d E:\test\study\backend
echo [1/2] 启动后端...
start "后端" cmd /k "python main.py"

timeout /t 3 >nul

cd /d E:\test\study\frontend
echo [2/2] 启动前端...
start "前端" cmd /k "npm start"

echo.
echo =====================================
echo 已启动！
echo 后端: http://localhost:8000
echo 前端: http://localhost:3000
echo =====================================
echo.
pause
