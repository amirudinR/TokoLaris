"""
Script untuk membuat installer MSI menggunakan cx_Freeze
"""

import sys
import os
from cx_Freeze import setup, Executable
import shutil

# Path ke file utama
main_script = "app.py"

# File dan folder yang perlu disertakan
include_files = []

# Tambahkan file Python modules
python_files = [
    'auth.py', 
    'database.py',
    'inventory.py',
    'pos.py',
    'reports.py',
    'receipt.py',
    'store_settings.py',
    'usb_scanner.py',
    'discount_system.py',
    'customer_system.py',
    'cash_management.py',
    'advanced_features.py'
]

for py_file in python_files:
    if os.path.exists(py_file):
        include_files.append(py_file)

# Tambahkan database jika ada
if os.path.exists('inventory_pos.db'):
    include_files.append('inventory_pos.db')

# Tambahkan folder .streamlit
if os.path.exists('.streamlit'):
    include_files.append(('.streamlit', '.streamlit'))

# Packages yang perlu di-include
packages = [
    "streamlit",
    "sqlite3", 
    "pandas",
    "plotly",
    "reportlab",
    "openpyxl",
    "qrcode",
    "PIL",
    "io",
    "base64",
    "hashlib",
    "datetime",
    "os",
    "sys"
]

# Modules yang perlu di-include
includes = [
    "streamlit.web.cli",
    "streamlit.runtime.scriptrunner.script_runner",
    "streamlit.components.v1.components",
]

# Build options
build_exe_options = {
    "packages": packages,
    "includes": includes,
    "include_files": include_files,
    "optimize": 2,
    "include_msvcrt": True,
}

# Target executable
target = Executable(
    script=main_script,
    target_name="TokoOlehOleh-POS.exe",
    base="Console",  # Gunakan "Win32GUI" jika tidak ingin console
    icon="icon.ico" if os.path.exists("icon.ico") else None
)

def create_msi():
    """Build aplikasi menjadi MSI"""
    
    print("🚀 Memulai build MSI...")
    print("📦 File yang akan dipackage:")
    
    for file in include_files:
        if isinstance(file, tuple):
            print(f"   ✅ {file[0]} -> {file[1]}")
        else:
            print(f"   ✅ {file}")
    
    try:
        setup(
            name="Toko Oleh-oleh POS System",
            version="1.0.0",
            description="Sistem Point of Sale untuk Toko Oleh-oleh",
            author="POS System Developer",
            options={"build_exe": build_exe_options, 
                    "bdist_msi": {"upgrade_code": "{12345678-1234-5678-9012-123456789012}"}},
            executables=[target]
        )
        
        print("\n✅ Build MSI berhasil!")
        print("📁 File MSI tersedia di folder: dist/")
        return True
        
    except Exception as e:
        print(f"\n❌ Error saat build MSI: {str(e)}")
        return False

if __name__ == "__main__":
    create_msi()