"""
Script utama untuk build installer Windows (EXE dan MSI)
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def install_requirements():
    """Install dependencies untuk build"""
    print("📦 Installing build requirements...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements_build.txt"], check=True)
        print("✅ Build requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def create_config_files():
    """Buat file konfigurasi yang diperlukan"""
    
    # Buat folder .streamlit jika belum ada
    streamlit_dir = Path('.streamlit')
    streamlit_dir.mkdir(exist_ok=True)
    
    # Buat config.toml untuk deployment
    config_content = """
[server]
headless = true
address = "127.0.0.1"
port = 5000
enableCORS = false
enableXsrfProtection = false

[browser]
gatherUsageStats = false
showErrorDetails = false

[client]
toolbarMode = "minimal"
showSidebarNavigation = false
"""
    
    config_path = streamlit_dir / 'config.toml'
    with open(config_path, 'w', encoding='utf-8') as f:
        f.write(config_content.strip())
    
    print("✅ Streamlit config created")

def create_launcher_script():
    """Buat script launcher untuk EXE"""
    launcher_content = '''
import streamlit.web.cli as stcli
import sys
import os

if __name__ == "__main__":
    # Set working directory
    if getattr(sys, 'frozen', False):
        # Running as bundled exe
        os.chdir(os.path.dirname(sys.executable))
    
    # Launch streamlit
    sys.argv = ["streamlit", "run", "app.py", "--server.port=5000", "--server.address=127.0.0.1"]
    sys.exit(stcli.main())
'''
    
    with open('launcher.py', 'w', encoding='utf-8') as f:
        f.write(launcher_content.strip())
    
    print("✅ Launcher script created")

def create_batch_files():
    """Buat batch files untuk build"""
    
    # Build EXE batch
    exe_batch = """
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
"""
    
    with open('build_exe.bat', 'w', encoding='utf-8') as f:
        f.write(exe_batch.strip())
    
    # Build MSI batch
    msi_batch = """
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
"""
    
    with open('build_msi.bat', 'w', encoding='utf-8') as f:
        f.write(msi_batch.strip())
    
    # Build both batch
    both_batch = """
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
"""
    
    with open('build_both.bat', 'w', encoding='utf-8') as f:
        f.write(both_batch.strip())
    
    print("✅ Batch files created")

def create_inno_setup_script():
    """Buat script untuk Inno Setup (advanced installer)"""
    
    inno_script = """
[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName=Toko Oleh-oleh POS System
AppVersion=1.0.0
AppPublisher=POS System Developer
DefaultDirName={autopf}\\TokoOlehOleh-POS
DisableProgramGroupPage=yes
OutputDir=dist
OutputBaseFilename=TokoOlehOleh-POS-Installer
SetupIconFile=icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest

[Languages]
Name: "indonesian"; MessagesFile: "compiler:Languages\\Indonesian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\\TokoOlehOleh-POS.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "inventory_pos.db"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: ".streamlit\\*"; DestDir: "{app}\\.streamlit"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\\Toko Oleh-oleh POS"; Filename: "{app}\\TokoOlehOleh-POS.exe"
Name: "{autodesktop}\\Toko Oleh-oleh POS"; Filename: "{app}\\TokoOlehOleh-POS.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\\TokoOlehOleh-POS.exe"; Description: "{cm:LaunchProgram,Toko Oleh-oleh POS}"; Flags: nowait postinstall skipifsilent
"""
    
    with open('installer.iss', 'w', encoding='utf-8') as f:
        f.write(inno_script.strip())
    
    print("✅ Inno Setup script created")

def create_readme():
    """Buat README untuk build process"""
    
    readme_content = """
# 📦 Panduan Build Installer Windows

## 🚀 Cara Build Aplikasi

### Prerequisites
1. Install Python 3.8+ 
2. Install semua dependencies: `pip install -r requirements_build.txt`

### Option 1: Build EXE (Recommended)
```bash
# Otomatis
python build_exe.py

# Atau menggunakan batch file
build_exe.bat
```

### Option 2: Build MSI
```bash
# Otomatis  
python build_msi.py bdist_msi

# Atau menggunakan batch file
build_msi.bat
```

### Option 3: Build Keduanya
```bash
# Build EXE dan MSI sekaligus
build_both.bat
```

## 📁 Output Files

Setelah build berhasil, file installer akan tersedia di folder `dist/`:

- **EXE**: `TokoOlehOleh-POS.exe` (standalone executable)
- **MSI**: `TokoOlehOleh-POS-1.0.0-win64.msi` (Windows installer package)

## 🎯 Cara Install & Jalankan

### EXE File:
1. Copy file `TokoOlehOleh-POS.exe` ke folder manapun
2. Double-click untuk menjalankan aplikasi
3. Browser akan otomatis membuka ke `http://localhost:5000`

### MSI File:
1. Double-click file MSI untuk install
2. Follow wizard installer
3. Jalankan dari Start Menu atau Desktop shortcut
4. Browser akan otomatis membuka ke aplikasi

## 🛠️ Troubleshooting

### Build Gagal?
1. Pastikan semua file Python ada di folder yang sama
2. Install ulang dependencies: `pip install -r requirements_build.txt`
3. Check log error dan install missing packages

### EXE Tidak Jalan?
1. Pastikan Windows Defender tidak memblokir
2. Jalankan sebagai Administrator jika perlu
3. Check apakah semua file database tersedia

### MSI Install Gagal?
1. Pastikan memiliki permission untuk install
2. Uninstall versi lama terlebih dahulu
3. Restart dan coba lagi

## 📋 File Structure After Install

```
TokoOlehOleh-POS/
├── TokoOlehOleh-POS.exe
├── inventory_pos.db
├── .streamlit/
│   └── config.toml
└── [other dependencies]
```

## 🔧 Advanced Building

Untuk installer yang lebih advanced, gunakan Inno Setup:
1. Install Inno Setup (https://jrsoftware.org/isinfo.php)  
2. Open file `installer.iss`
3. Compile untuk mendapatkan installer professional

---

**Catatan**: File EXE berukuran besar (~100MB+) karena menyertakan seluruh Python runtime dan dependencies. Ini normal untuk aplikasi Python yang di-package.
"""
    
    with open('BUILD_README.md', 'w', encoding='utf-8') as f:
        f.write(readme_content.strip())
    
    print("✅ Build README created")

def main():
    """Main build preparation function"""
    print("🏗️  Preparing build environment for Windows installers...")
    print("=" * 60)
    
    # Create all necessary files
    create_config_files()
    create_launcher_script()
    create_batch_files()
    create_inno_setup_script()
    create_readme()
    
    print("\n" + "=" * 60)
    print("✅ Build environment ready!")
    print("\n📋 Next Steps:")
    print("1. Install build requirements: pip install -r requirements_build.txt")
    print("2. Build EXE: run build_exe.bat")
    print("3. Build MSI: run build_msi.bat") 
    print("4. Or build both: run build_both.bat")
    print("\n📁 Installer files will be in the 'dist/' folder")
    print("📖 Read BUILD_README.md for detailed instructions")

if __name__ == "__main__":
    main()