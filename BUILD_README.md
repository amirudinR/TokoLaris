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