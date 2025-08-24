# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

# Path ke project directory
project_path = Path.cwd()

# Data files yang perlu disertakan
datas = []

# Tambahkan semua file Python modules
python_modules = [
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

for module in python_modules:
    if (project_path / module).exists():
        datas.append((str(project_path / module), '.'))

# Tambahkan database jika ada
if (project_path / 'inventory_pos.db').exists():
    datas.append((str(project_path / 'inventory_pos.db'), '.'))

# Tambahkan config streamlit
if (project_path / '.streamlit').exists():
    datas.append((str(project_path / '.streamlit'), '.streamlit'))

# Hidden imports yang diperlukan
hiddenimports = [
    'streamlit',
    'streamlit.web.cli',
    'streamlit.runtime.scriptrunner.script_runner',
    'streamlit.components.v1',
    'sqlite3',
    'pandas',
    'plotly',
    'plotly.graph_objects',
    'plotly.express',
    'reportlab',
    'reportlab.pdfgen.canvas',
    'reportlab.lib.pagesizes',
    'reportlab.lib.units', 
    'reportlab.platypus',
    'openpyxl',
    'qrcode',
    'PIL',
    'PIL.Image',
    'hashlib',
    'io',
    'base64',
    'datetime',
    'typing',
    'pathlib'
]

# Collect all untuk packages besar
collect_alls = [
    'streamlit',
    'plotly', 
    'reportlab'
]

a = Analysis(
    ['main_launcher.py'],
    pathex=[str(project_path)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib'],
    noarchive=False,
)

# Collect all specified packages
for pkg in collect_alls:
    a.binaries += collect_dynamic_libs(pkg)
    a.datas += collect_data_files(pkg)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='TokoOlehOleh-POS',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico' if (project_path / 'icon.ico').exists() else None
)