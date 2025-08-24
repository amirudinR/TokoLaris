"""
Script untuk membuild aplikasi menjadi EXE menggunakan PyInstaller
"""

import PyInstaller.__main__
import os
import sys
import shutil
from pathlib import Path

def create_exe():
    """Build aplikasi menjadi EXE"""
    
    # Hapus folder dist dan build jika ada
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    if os.path.exists('build'):
        shutil.rmtree('build')
    
    # Path ke semua file yang dibutuhkan
    current_dir = Path.cwd()
    
    # Daftar file Python yang perlu di-include
    python_files = [
        'app.py',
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
    
    # Build arguments untuk PyInstaller
    args = [
        '--name=TokoOlehOleh-POS',
        '--onefile',
        '--windowed',  # Tidak ada console window
        '--icon=icon.ico',  # Jika ada icon
        '--add-data=.streamlit;.streamlit',
        '--hidden-import=streamlit',
        '--hidden-import=sqlite3',
        '--hidden-import=pandas',
        '--hidden-import=plotly',
        '--hidden-import=reportlab',
        '--hidden-import=openpyxl',
        '--hidden-import=qrcode',
        '--hidden-import=PIL',
        '--collect-all=streamlit',
        '--collect-all=plotly',
        '--collect-all=reportlab',
        'app.py'
    ]
    
    # Tambahkan file Python lainnya
    for py_file in python_files[1:]:  # Skip app.py karena sudah ada
        if os.path.exists(py_file):
            args.append(f'--add-data={py_file};.')
    
    print("🚀 Memulai build EXE...")
    print("📦 File yang akan dipackage:")
    for file in python_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} (tidak ditemukan)")
    
    try:
        PyInstaller.__main__.run(args)
        
        # Salin database dan file lainnya ke folder dist
        dist_folder = current_dir / 'dist'
        if dist_folder.exists():
            print("\n📋 Menyalin file pendukung...")
            
            # Salin database jika ada
            if os.path.exists('inventory_pos.db'):
                shutil.copy2('inventory_pos.db', dist_folder)
                print("   ✅ Database disalin")
            
            # Buat folder .streamlit di dist
            streamlit_dist = dist_folder / '.streamlit'
            streamlit_dist.mkdir(exist_ok=True)
            
            if os.path.exists('.streamlit/config.toml'):
                shutil.copy2('.streamlit/config.toml', streamlit_dist)
                print("   ✅ Config Streamlit disalin")
        
        print("\n✅ Build EXE berhasil!")
        print(f"📁 File EXE tersedia di: {dist_folder}")
        print(f"🎯 Nama file: TokoOlehOleh-POS.exe")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error saat build EXE: {str(e)}")
        return False

if __name__ == "__main__":
    create_exe()