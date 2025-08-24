@echo off
echo 🚀 Building both EXE and MSI installers...
echo.

echo 📦 Step 1: Building EXE...
call build_exe.bat

echo.
echo 📦 Step 2: Building MSI...
call build_msi.bat

echo.
echo ✅ Build process completed!
echo 📁 Check the 'dist' folder for installer files
pause