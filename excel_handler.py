import pandas as pd
import sqlite3
import streamlit as st
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows
import io

def export_products_to_excel():
    """Export products to Excel with formatting"""
    conn = sqlite3.connect('inventory_pos.db')
    
    # Get products data
    df = pd.read_sql_query('''
        SELECT 
            id as "ID",
            name as "Nama Produk", 
            category as "Kategori", 
            barcode as "Barcode",
            buy_price as "Harga Beli", 
            sell_price as "Harga Jual",
            stock as "Stok", 
            reorder_level as "Minimum Stok",
            description as "Deskripsi",
            created_at as "Tanggal Dibuat",
            updated_at as "Terakhir Diupdate"
        FROM products 
        ORDER BY category, name
    ''', conn)
    conn.close()
    
    if df.empty:
        return None
    
    # Create Excel workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data Produk"
    
    # Add headers
    for r in dataframe_to_rows(df, index=False, header=True):
        ws.append(r)
    
    # Format headers
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Format data cells
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
        for cell in row:
            cell.border = thin_border
            cell.alignment = Alignment(vertical="center")
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Save to bytes
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

def export_sales_report_to_excel(start_date, end_date):
    """Export sales report to Excel"""
    conn = sqlite3.connect('inventory_pos.db')
    
    # Get transactions data
    transactions_df = pd.read_sql_query(f'''
        SELECT 
            t.id as "ID Transaksi",
            t.total_amount as "Total",
            t.payment_method as "Metode Pembayaran",
            t.created_at as "Waktu Transaksi",
            u.username as "Kasir"
        FROM transactions t
        LEFT JOIN users u ON t.user_id = u.id
        WHERE DATE(t.created_at) BETWEEN '{start_date}' AND '{end_date}'
        ORDER BY t.created_at DESC
    ''', conn)
    
    # Get transaction items data
    items_df = pd.read_sql_query(f'''
        SELECT 
            t.id as "ID Transaksi",
            p.name as "Nama Produk",
            p.category as "Kategori",
            ti.quantity as "Jumlah",
            ti.unit_price as "Harga Satuan",
            ti.total_price as "Total Harga",
            t.created_at as "Waktu Transaksi"
        FROM transactions t
        JOIN transaction_items ti ON t.id = ti.transaction_id
        JOIN products p ON ti.product_id = p.id
        WHERE DATE(t.created_at) BETWEEN '{start_date}' AND '{end_date}'
        ORDER BY t.created_at DESC, t.id
    ''', conn)
    
    # Get summary data
    summary_df = pd.read_sql_query(f'''
        SELECT 
            DATE(t.created_at) as "Tanggal",
            COUNT(*) as "Jumlah Transaksi",
            SUM(t.total_amount) as "Total Penjualan",
            AVG(t.total_amount) as "Rata-rata Transaksi"
        FROM transactions t
        WHERE DATE(t.created_at) BETWEEN '{start_date}' AND '{end_date}'
        GROUP BY DATE(t.created_at)
        ORDER BY DATE(t.created_at)
    ''', conn)
    
    conn.close()
    
    # Create Excel workbook with multiple sheets
    wb = openpyxl.Workbook()
    
    # Remove default sheet
    wb.remove(wb.active)
    
    def format_worksheet(ws, df, sheet_name):
        ws.title = sheet_name
        
        # Add data
        for r in dataframe_to_rows(df, index=False, header=True):
            ws.append(r)
        
        # Format headers
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        for cell in ws[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
        
        # Format data cells
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                cell.border = thin_border
                cell.alignment = Alignment(vertical="center")
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    # Create worksheets
    if not summary_df.empty:
        ws_summary = wb.create_sheet("Ringkasan Harian")
        format_worksheet(ws_summary, summary_df, "Ringkasan Harian")
    
    if not transactions_df.empty:
        ws_transactions = wb.create_sheet("Daftar Transaksi")
        format_worksheet(ws_transactions, transactions_df, "Daftar Transaksi")
    
    if not items_df.empty:
        ws_items = wb.create_sheet("Detail Item")
        format_worksheet(ws_items, items_df, "Detail Item")
    
    # If no data, create empty sheet
    if summary_df.empty and transactions_df.empty and items_df.empty:
        ws_empty = wb.create_sheet("No Data")
        ws_empty.append(["Tidak ada data untuk periode yang dipilih"])
    
    # Save to bytes
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

def import_products_from_excel(uploaded_file):
    """Import products from uploaded Excel file"""
    try:
        # Read Excel file
        df = pd.read_excel(uploaded_file)
        
        # Expected columns mapping
        column_mapping = {
            'Nama': 'name',
            'Nama Produk': 'name',
            'Kategori': 'category',
            'Barcode': 'barcode',
            'Harga Beli': 'buy_price',
            'Harga Jual': 'sell_price',
            'Stok': 'stock',
            'Stok Awal': 'stock',
            'Minimum Stok': 'reorder_level',
            'Min Stok': 'reorder_level',
            'Deskripsi': 'description'
        }
        
        # Rename columns
        df_renamed = df.rename(columns=column_mapping)
        
        # Check required columns
        required_columns = ['name', 'category', 'buy_price', 'sell_price']
        missing_columns = [col for col in required_columns if col not in df_renamed.columns]
        
        if missing_columns:
            return False, f"Kolom yang diperlukan tidak ada: {', '.join(missing_columns)}"
        
        # Fill default values
        if 'barcode' not in df_renamed.columns:
            df_renamed['barcode'] = None
        if 'stock' not in df_renamed.columns:
            df_renamed['stock'] = 0
        if 'reorder_level' not in df_renamed.columns:
            df_renamed['reorder_level'] = 10
        if 'description' not in df_renamed.columns:
            df_renamed['description'] = ''
        
        # Import to database
        conn = sqlite3.connect('inventory_pos.db')
        cursor = conn.cursor()
        
        success_count = 0
        error_messages = []
        
        for index, row in df_renamed.iterrows():
            try:
                # Validate data
                name = str(row['name']).strip()
                category = str(row['category']).strip()
                
                if not name or not category:
                    error_messages.append(f"Baris {index + 2}: Nama dan kategori harus diisi")
                    continue
                
                # Generate barcode if not provided
                barcode = str(row['barcode']).strip() if pd.notna(row['barcode']) else None
                if not barcode or barcode == 'nan':
                    cursor.execute("SELECT MAX(id) FROM products")
                    max_id = cursor.fetchone()[0] or 0
                    barcode = f"IMP{max_id + success_count + 1:06d}"
                
                # Insert product
                cursor.execute('''
                    INSERT INTO products (name, category, barcode, buy_price, sell_price, stock, reorder_level, description)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    name,
                    category,
                    barcode,
                    float(row['buy_price']),
                    float(row['sell_price']),
                    int(row['stock']) if pd.notna(row['stock']) else 0,
                    int(row['reorder_level']) if pd.notna(row['reorder_level']) else 10,
                    str(row['description']) if pd.notna(row['description']) else ''
                ))
                
                success_count += 1
                
            except Exception as e:
                error_messages.append(f"Baris {index + 2}: {str(e)}")
        
        conn.commit()
        conn.close()
        
        if error_messages:
            return success_count, f"Berhasil import {success_count} produk. Error: " + "; ".join(error_messages[:5])
        else:
            return success_count, f"Berhasil import {success_count} produk"
        
    except Exception as e:
        return False, f"Error membaca file Excel: {str(e)}"

def create_product_template():
    """Create Excel template for product import"""
    template_data = {
        'Nama': ['Keripik Singkong Original', 'Dodol Betawi', 'Teh Celup Melati'],
        'Kategori': ['Snack', 'Snack', 'Minuman'],
        'Barcode': ['KS001', 'DB001', 'TC001'],
        'Harga Beli': [8000, 15000, 5000],
        'Harga Jual': [12000, 22000, 8000],
        'Stok': [50, 25, 100],
        'Minimum Stok': [10, 5, 20],
        'Deskripsi': ['Keripik singkong renyah original', 'Dodol khas Betawi asli', 'Teh celup rasa melati']
    }
    
    df = pd.DataFrame(template_data)
    
    # Create Excel workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Template Import Produk"
    
    # Add data
    for r in dataframe_to_rows(df, index=False, header=True):
        ws.append(r)
    
    # Format headers
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Add instructions sheet
    ws_instructions = wb.create_sheet("Petunjuk")
    instructions = [
        ["PETUNJUK PENGGUNAAN TEMPLATE IMPORT PRODUK"],
        [""],
        ["1. Isi data produk pada sheet 'Template Import Produk'"],
        ["2. Kolom yang WAJIB diisi:"],
        ["   - Nama: Nama produk"],
        ["   - Kategori: Kategori produk"],
        ["   - Harga Beli: Harga beli produk"],
        ["   - Harga Jual: Harga jual produk"],
        [""],
        ["3. Kolom opsional:"],
        ["   - Barcode: Jika kosong akan di-generate otomatis"],
        ["   - Stok: Default 0 jika kosong"],
        ["   - Minimum Stok: Default 10 jika kosong"],
        ["   - Deskripsi: Keterangan produk"],
        [""],
        ["4. Simpan file sebagai Excel (.xlsx)"],
        ["5. Upload file melalui menu Import/Export di aplikasi"],
        [""],
        ["CATATAN:"],
        ["- Pastikan format data sesuai dengan contoh"],
        ["- Harga harus berupa angka tanpa titik atau koma"],
        ["- Barcode harus unik untuk setiap produk"]
    ]
    
    for instruction in instructions:
        ws_instructions.append(instruction)
    
    # Format instructions
    ws_instructions['A1'].font = Font(bold=True, size=14)
    
    # Auto-adjust column widths
    for ws in wb.worksheets:
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    # Save to bytes
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
