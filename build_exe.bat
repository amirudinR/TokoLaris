@echo off
echo 🚀 Building EXE installer...
python build_exe.py
if %ERRORLEVEL% == 0 (
    echo ✅ EXE build completed successfully!
    echo 📁 Check the 'dist' folder for TokoOlehOleh-POS.exe
) else (
    echo ❌ EXE build failed!
)
pause