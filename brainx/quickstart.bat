@echo off
REM BrainX AI - Quick Start Batch Script
REM This script helps you get BrainX AI up and running quickly on Windows

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║                  🧠 BrainX AI - Quick Start                    ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

REM Check Node.js
echo ✓ Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Node.js is not installed. Please install from https://nodejs.org/
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('node --version') do echo   Found: %%i

REM Check npm
echo ✓ Checking npm...
npm --version >nul 2>&1
if errorlevel 1 (
    echo ✗ npm is not installed.
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('npm --version') do echo   Found: %%i

echo.
echo 📦 Your project is ready!
echo.
echo ═════════════════════════════════════════════════════════════════
echo                      GETTING STARTED
echo ═════════════════════════════════════════════════════════════════
echo.
echo 1️⃣  START FRONTEND (in terminal 1):
echo    npm run dev
echo.
echo    ➜ Frontend: http://localhost:3000
echo.
echo 2️⃣  START BACKEND (in terminal 2):
echo.
echo    Option A - Python:
echo    python backend_example.py
echo.
echo    Option B - Node.js:
echo    npm install express cors body-parser
echo    node backend_example.js
echo.
echo    ➜ Backend: http://localhost:8000
echo.
echo 3️⃣  TEST THE APP:
echo    ✓ Go to http://localhost:3000
echo    ✓ Enter your name
echo    ✓ Start chatting with BrainX AI! 🚀
echo.
echo ═════════════════════════════════════════════════════════════════
echo.
echo 📝 CONFIGURATION:
echo    Edit .env to change backend URL
echo.
echo 📚 DOCUMENTATION:
echo    - README.md: Features and API documentation
echo    - SETUP.md: Detailed setup and troubleshooting
echo.
echo 🔗 QUICK LINKS:
echo    - Frontend: http://localhost:3000
echo    - Backend API: http://localhost:8000
echo    - Health Check: http://localhost:8000/health
echo.
echo ═════════════════════════════════════════════════════════════════
echo.
echo ✨ Happy coding! BrainX AI awaits... 🧠✨
echo.
pause
