"""
Setup script untuk membuat installer MSI
"""

from distutils.core import setup
import py2exe
import sys
import os

# Tambahkan folder saat ini ke path
sys.path.append('.')

# Data files yang perlu disertakan
data_files = [
    ('.', ['inventory_pos.db'] if os.path.exists('inventory_pos.db') else []),
    ('.streamlit', ['.streamlit/config.toml'] if os.path.exists('.streamlit/config.toml') else []),
]

# Module yang perlu di-include
includes = [
    'streamlit',
    'sqlite3',
    'pandas', 
    'plotly',
    'reportlab',
    'openpyxl',
    'qrcode',
    'PIL',
    'hashlib',
    'datetime',
    'io',
    'base64'
]

# Options untuk py2exe
options = {
    'py2exe': {
        'includes': includes,
        'packages': ['streamlit', 'plotly', 'reportlab'],
        'dll_excludes': ['w9xpopen.exe'],
        'bundle_files': 1,  # Bundle semua dalam satu EXE
        'compressed': True,
        'optimize': 2
    }
}

setup(
    name='Toko Oleh-oleh POS System',
    version='1.0.0',
    description='Sistem Point of Sale untuk Toko Oleh-oleh',
    author='POS System Developer',
    
    # Console application
    console=[{
        'script': 'app.py',
        'dest_base': 'TokoOlehOleh-POS'
    }],
    
    options=options,
    data_files=data_files,
    zipfile=None  # Tidak buat library.zip terpisah
)