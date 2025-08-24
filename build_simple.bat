@echo off
echo 🚀 Building Toko Oleh-oleh POS System...
echo ============================================

echo 📦 Installing build requirements...
pip install PyInstaller cx_Freeze

echo 🔨 Building EXE with PyInstaller...
pyinstaller --name="TokoOlehOleh-POS" --onefile --console --add-data=".streamlit;.streamlit" main_launcher.py

if %ERRORLEVEL% == 0 (
    echo.
    echo ✅ Build completed successfully!
    echo 📁 EXE file location: dist\TokoOlehOleh-POS.exe
    echo.
    echo 📋 To distribute:
    echo    1. Copy the entire 'dist' folder
    echo    2. Or just copy TokoOlehOleh-POS.exe + inventory_pos.db
    echo.
    echo 🚀 Testing the EXE...
    cd dist
    echo Starting application...
    TokoOlehOleh-POS.exe
) else (
    echo ❌ Build failed! Check the error messages above.
)

pause