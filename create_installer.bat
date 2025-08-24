@echo off
title Toko Oleh-oleh POS - Build Installer
color 0A

echo.
echo ========================================================
echo      🏪 TOKO OLEH-OLEH POS INSTALLER BUILDER
echo ========================================================
echo.

echo 📋 Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found! Please install Python 3.8+ first.
    echo    Download from: https://python.org
    pause
    exit /b 1
)
echo ✅ Python found

echo.
echo 📦 Installing build dependencies...
echo    This may take a few minutes...
pip install PyInstaller --quiet
if %errorlevel% neq 0 (
    echo ❌ Failed to install PyInstaller
    echo    Try running as Administrator
    pause
    exit /b 1
)
echo ✅ PyInstaller installed

echo.
echo 🔨 Building Windows EXE...
echo    Creating portable executable...

pyinstaller --name="TokoOlehOleh-POS" ^
    --onefile ^
    --console ^
    --add-data=".streamlit;.streamlit" ^
    --hidden-import=streamlit ^
    --hidden-import=sqlite3 ^
    --hidden-import=pandas ^
    --hidden-import=plotly ^
    --hidden-import=reportlab ^
    --hidden-import=openpyxl ^
    --hidden-import=qrcode ^
    --hidden-import=PIL ^
    --collect-all=streamlit ^
    main_launcher.py

if %errorlevel% neq 0 (
    echo.
    echo ❌ Build failed! Check error messages above.
    pause
    exit /b 1
)

echo.
echo 📁 Copying additional files...
if exist "inventory_pos.db" (
    copy "inventory_pos.db" "dist\" >nul
    echo ✅ Database copied
)

if exist ".streamlit\config.toml" (
    if not exist "dist\.streamlit" mkdir "dist\.streamlit"
    copy ".streamlit\config.toml" "dist\.streamlit\" >nul
    echo ✅ Config copied
)

echo.
echo ========================================================
echo                    🎉 BUILD SUCCESS!
echo ========================================================
echo.
echo 📁 Your installer is ready in the 'dist' folder:
echo    📄 TokoOlehOleh-POS.exe
echo.
echo 💡 To distribute:
echo    1. Copy the entire 'dist' folder, OR
echo    2. Copy just the .exe file (recommended)
echo.
echo 🚀 Testing the application...
echo    Starting in 3 seconds...
timeout /t 3 >nul

cd dist
echo.
echo 🌐 Launching Toko Oleh-oleh POS System...
echo    Browser will open automatically
echo    Default login: admin / admin123
echo.

start "" "TokoOlehOleh-POS.exe"

echo.
echo ✅ Application started successfully!
echo 📱 Check your browser at: http://localhost:5000
echo.
echo ========================================================
echo    Thank you for using Toko Oleh-oleh POS System!
echo ========================================================
echo.

pause