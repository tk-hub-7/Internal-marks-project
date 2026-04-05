@echo off
echo ========================================
echo   Student Portal - ngrok Launcher
echo ========================================
echo.

REM Check if ngrok exists
if not exist ngrok.exe (
    echo ERROR: ngrok.exe not found!
    echo.
    echo Please download ngrok from: https://ngrok.com/download
    echo Extract ngrok.exe to this folder.
    echo.
    pause
    exit
)

echo Starting ngrok tunnel...
echo.
echo Keep this window open!
echo Your public URL will appear below.
echo.
echo ========================================
echo.

ngrok http 5000

pause
