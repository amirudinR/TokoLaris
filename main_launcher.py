#!/usr/bin/env python3
"""
Main launcher untuk aplikasi POS yang akan di-package menjadi EXE
"""

import os
import sys
import webbrowser
import threading
import time
import subprocess
from pathlib import Path

def setup_environment():
    """Setup environment untuk aplikasi"""
    
    # Set working directory ke lokasi executable
    if getattr(sys, 'frozen', False):
        # Running dalam bundled executable
        application_path = os.path.dirname(sys.executable)
    else:
        # Running dalam development
        application_path = os.path.dirname(os.path.abspath(__file__))
    
    os.chdir(application_path)
    
    # Pastikan database ada
    db_path = Path(application_path) / 'inventory_pos.db'
    if not db_path.exists():
        print("Initializing database...")
        # Import dan jalankan database initialization
        try:
            from database import init_database
            init_database()
            print("✅ Database initialized successfully!")
        except Exception as e:
            print(f"❌ Database initialization failed: {e}")
    
    return application_path

def open_browser():
    """Buka browser ke aplikasi setelah delay"""
    time.sleep(3)  # Tunggu streamlit server start
    webbrowser.open('http://localhost:5000')

def main():
    """Main function untuk menjalankan aplikasi"""
    
    print("🚀 Starting Toko Oleh-oleh POS System...")
    
    # Setup environment
    app_path = setup_environment()
    print(f"📁 Working directory: {app_path}")
    
    # Start browser opener thread
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    print("🌐 Starting web interface...")
    print("📱 Browser akan terbuka otomatis di http://localhost:5000")
    print("⏹️  Tekan Ctrl+C untuk keluar")
    
    try:
        # Import dan jalankan streamlit
        import streamlit.web.cli as stcli
        
        # Set streamlit arguments
        sys.argv = [
            "streamlit", 
            "run", 
            "app.py",
            "--server.port=5000",
            "--server.address=localhost",
            "--server.headless=true",
            "--browser.gatherUsageStats=false"
        ]
        
        # Jalankan streamlit
        stcli.main()
        
    except KeyboardInterrupt:
        print("\n👋 Aplikasi ditutup oleh user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error menjalankan aplikasi: {e}")
        input("Tekan Enter untuk keluar...")
        sys.exit(1)

if __name__ == "__main__":
    main()