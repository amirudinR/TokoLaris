@echo off
echo 🚀 Building MSI installer...
python build_msi.py bdist_msi
if %ERRORLEVEL% == 0 (
    echo ✅ MSI build completed successfully!
    echo 📁 Check the 'dist' folder for the MSI file
) else (
    echo ❌ MSI build failed!
)
pause