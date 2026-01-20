@echo off
chcp 65001 >nul
echo Checking installation...
echo.

echo [1] Checking Python...
python --version
if errorlevel 1 (
    echo Python not found or not in PATH
) else (
    echo Python OK
)
echo.

echo [2] Checking Node.js...
node --version
if errorlevel 1 (
    echo Node.js not found or not in PATH
) else (
    echo Node.js OK
)
echo.

echo [3] Checking npm...
npm --version
if errorlevel 1 (
    echo npm not found
) else (
    echo npm OK
)
echo.

echo [4] Checking pip...
pip --version
if errorlevel 1 (
    echo pip not found
) else (
    echo pip OK
)
echo.

pause
