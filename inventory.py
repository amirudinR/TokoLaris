import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

def inventory_page():
    """Inventory management page"""
    st.subheader("📦 Manajemen Inventory")
    
    # Check permissions
    if st.session_state.user_role != 'admin':
        # Sales can only view inventory
        view_inventory_only()
        return
    
    # Admin has full access
    tabs = st.tabs(["📋 Daftar Produk", "➕ Tambah Produk", "📊 Laporan Stok", "📁 Import/Export"])
    
    with tabs[0]:
        product_list()
    
    with tabs[1]:
        add_product()
    
    with tabs[2]:
        stock_report()
    
    with tabs[3]:
        import_export_products()

def view_inventory_only():
    """Read-only inventory view for sales role"""
    conn = sqlite3.connect('inventory_pos.db')
    
    # Search and filter
    col1, col2 = st.columns([2, 1])
    with col1:
        search_term = st.text_input("🔍 Cari Produk", placeholder="Nama produk atau barcode")
    with col2:
        category_filter = st.selectbox("Kategori", ["Semua"] + get_categories())
    
    # Build query
    query = "SELECT * FROM products WHERE 1=1"
    params = []
    
    if search_term:
        query += " AND (name LIKE ? OR barcode LIKE ?)"
        params.extend([f"%{search_term}%", f"%{search_term}%"])
    
    if category_filter != "Semua":
        query += " AND category = ?"
        params.append(category_filter)
    
    query += " ORDER BY name"
    
    # Execute query
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    
    if not df.empty:
        # Display products in a nice format
        for index, row in df.iterrows():
            col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
            
            with col1:
                st.write(f"**{row['name']}**")
                st.caption(f"Kategori: {row['category']}")
                if row['barcode']:
                    st.caption(f"Barcode: {row['barcode']}")
            
            with col2:
                st.write(f"Harga Jual: Rp {row['sell_price']:,.0f}")
            
            with col3:
                stock_color = "🔴" if row['stock'] <= row['reorder_level'] else "🟢"
                st.write(f"Stok: {stock_color} {row['stock']}")
            
            with col4:
                st.write("")  # Spacer
            
            st.markdown("---")
    else:
        st.info("Tidak ada produk ditemukan")

def product_list():
    """Display and manage product list"""
    conn = sqlite3.connect('inventory_pos.db')
    
    # Search and filter
    col1, col2 = st.columns([2, 1])
    with col1:
        search_term = st.text_input("🔍 Cari Produk", placeholder="Nama produk atau barcode")
    with col2:
        category_filter = st.selectbox("Kategori", ["Semua"] + get_categories())
    
    # Build query
    query = "SELECT * FROM products WHERE 1=1"
    params = []
    
    if search_term:
        query += " AND (name LIKE ? OR barcode LIKE ?)"
        params.extend([f"%{search_term}%", f"%{search_term}%"])
    
    if category_filter != "Semua":
        query += " AND category = ?"
        params.append(category_filter)
    
    query += " ORDER BY name"
    
    # Execute query
    df = pd.read_sql_query(query, conn, params=params)
    
    if not df.empty:
        # Display products with edit capability
        for index, row in df.iterrows():
            with st.expander(f"{row['name']} - Stok: {row['stock']}"):
                edit_product(row)
    else:
        st.info("Tidak ada produk ditemukan")
    
    conn.close()

def edit_product(product):
    """Edit product form"""
    with st.form(f"edit_product_{product['id']}"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Nama Produk", value=product['name'])
            category = st.selectbox("Kategori", get_categories(), 
                                  index=get_categories().index(product['category']) 
                                  if product['category'] in get_categories() else 0)
            barcode = st.text_input("Barcode", value=product['barcode'] or "")
            buy_price = st.number_input("Harga Beli", value=float(product['buy_price']), min_value=0.0)
        
        with col2:
            sell_price = st.number_input("Harga Jual", value=float(product['sell_price']), min_value=0.0)
            stock = st.number_input("Stok", value=int(product['stock']), min_value=0)
            reorder_level = st.number_input("Batas Minimum Stok", value=int(product['reorder_level']), min_value=0)
            description = st.text_area("Deskripsi", value=product['description'] or "")
        
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            update_button = st.form_submit_button("💾 Update", use_container_width=True)
        with col2:
            delete_button = st.form_submit_button("🗑️ Hapus", use_container_width=True)
        
        if update_button:
            conn = sqlite3.connect('inventory_pos.db')
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE products 
                SET name=?, category=?, barcode=?, buy_price=?, sell_price=?, 
                    stock=?, reorder_level=?, description=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            ''', (name, category, barcode or None, buy_price, sell_price, 
                  stock, reorder_level, description, product['id']))
            
            conn.commit()
            conn.close()
            st.success("Produk berhasil diupdate!")
            st.rerun()
        
        if delete_button:
            conn = sqlite3.connect('inventory_pos.db')
            cursor = conn.cursor()
            
            # Check if product is used in transactions
            cursor.execute("SELECT COUNT(*) FROM transaction_items WHERE product_id = ?", (product['id'],))
            if cursor.fetchone()[0] > 0:
                st.error("Produk tidak dapat dihapus karena sudah digunakan dalam transaksi!")
            else:
                cursor.execute("DELETE FROM products WHERE id = ?", (product['id'],))
                conn.commit()
                st.success("Produk berhasil dihapus!")
                st.rerun()
            
            conn.close()

def add_product():
    """Add new product form"""
    with st.form("add_product"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Nama Produk *")
            category = st.selectbox("Kategori *", get_categories())
            barcode = st.text_input("Barcode", help="Opsional, akan di-generate otomatis jika kosong")
            buy_price = st.number_input("Harga Beli *", min_value=0.0, value=0.0)
        
        with col2:
            sell_price = st.number_input("Harga Jual *", min_value=0.0, value=0.0)
            stock = st.number_input("Stok Awal", min_value=0, value=0)
            reorder_level = st.number_input("Batas Minimum Stok", min_value=0, value=10)
            description = st.text_area("Deskripsi", help="Deskripsi produk (opsional)")
        
        submitted = st.form_submit_button("➕ Tambah Produk", use_container_width=True)
        
        if submitted:
            if name and category and buy_price >= 0 and sell_price >= 0:
                conn = sqlite3.connect('inventory_pos.db')
                cursor = conn.cursor()
                
                # Generate barcode if not provided
                if not barcode:
                    cursor.execute("SELECT MAX(id) FROM products")
                    max_id = cursor.fetchone()[0] or 0
                    barcode = f"PRD{max_id + 1:06d}"
                
                try:
                    cursor.execute('''
                        INSERT INTO products (name, category, barcode, buy_price, sell_price, stock, reorder_level, description)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (name, category, barcode, buy_price, sell_price, stock, reorder_level, description))
                    
                    conn.commit()
                    conn.close()
                    st.success("Produk berhasil ditambahkan!")
                    st.rerun()
                    
                except sqlite3.IntegrityError:
                    st.error("Barcode sudah ada! Gunakan barcode yang berbeda.")
                    conn.close()
            else:
                st.error("Harap isi semua field yang wajib (*)")

def stock_report():
    """Stock level report"""
    conn = sqlite3.connect('inventory_pos.db')
    
    # Stock summary
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM products WHERE stock <= reorder_level")
    low_stock_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM products WHERE stock = 0")
    out_of_stock_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0]
    
    cursor.execute("SELECT SUM(stock * buy_price) FROM products")
    total_value = cursor.fetchone()[0] or 0
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Produk", total_products)
    with col2:
        st.metric("Stok Menipis", low_stock_count)
    with col3:
        st.metric("Habis", out_of_stock_count)
    with col4:
        st.metric("Nilai Inventory", f"Rp {total_value:,.0f}")
    
    # Low stock alert
    if low_stock_count > 0:
        st.warning(f"⚠️ {low_stock_count} produk perlu restok!")
        
        df_low_stock = pd.read_sql_query('''
            SELECT name, category, stock, reorder_level, 
                   (reorder_level - stock) as need_to_order
            FROM products 
            WHERE stock <= reorder_level
            ORDER BY stock ASC
        ''', conn)
        
        st.subheader("Produk yang Perlu Restok")
        st.dataframe(df_low_stock, use_container_width=True)
    
    # Full stock report
    st.subheader("Laporan Stok Lengkap")
    df_full = pd.read_sql_query('''
        SELECT name as "Nama Produk", category as "Kategori", 
               stock as "Stok", reorder_level as "Min. Stok",
               buy_price as "Harga Beli", sell_price as "Harga Jual",
               (stock * buy_price) as "Nilai Stok"
        FROM products 
        ORDER BY category, name
    ''', conn)
    
    st.dataframe(df_full, use_container_width=True)
    conn.close()

def import_export_products():
    """Import and export products to/from Excel"""
    st.subheader("📁 Import/Export Produk")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📥 Import dari Excel")
        
        uploaded_file = st.file_uploader(
            "Pilih file Excel", 
            type=['xlsx', 'xls'],
            help="Format: Nama, Kategori, Barcode, Harga Beli, Harga Jual, Stok, Min Stok, Deskripsi"
        )
        
        if uploaded_file is not None:
            try:
                df = pd.read_excel(uploaded_file)
                st.write("Preview data:")
                st.dataframe(df.head())
                
                if st.button("Import Data"):
                    import_success, import_errors = import_products_from_excel(df)
                    if import_success > 0:
                        st.success(f"Berhasil import {import_success} produk!")
                    if import_errors:
                        st.error(f"Error pada {len(import_errors)} baris")
                        for error in import_errors:
                            st.write(f"- {error}")
                    st.rerun()
                        
            except Exception as e:
                st.error(f"Error membaca file: {str(e)}")
        
        # Show import template
        if st.button("📋 Download Template Excel"):
            template_data = {
                'Nama': ['Contoh Produk 1', 'Contoh Produk 2'],
                'Kategori': ['Snack', 'Minuman'],
                'Barcode': ['BAR001', 'BAR002'],
                'Harga Beli': [5000, 8000],
                'Harga Jual': [7500, 12000],
                'Stok': [100, 50],
                'Min Stok': [10, 5],
                'Deskripsi': ['Deskripsi produk 1', 'Deskripsi produk 2']
            }
            template_df = pd.DataFrame(template_data)
            csv = template_df.to_csv(index=False)
            st.download_button(
                label="Download Template",
                data=csv,
                file_name="template_produk.csv",
                mime="text/csv"
            )
    
    with col2:
        st.subheader("📤 Export ke Excel")
        
        conn = sqlite3.connect('inventory_pos.db')
        df = pd.read_sql_query('''
            SELECT name as "Nama", category as "Kategori", barcode as "Barcode",
                   buy_price as "Harga Beli", sell_price as "Harga Jual",
                   stock as "Stok", reorder_level as "Min Stok",
                   description as "Deskripsi", created_at as "Dibuat"
            FROM products 
            ORDER BY category, name
        ''', conn)
        conn.close()
        
        if not df.empty:
            st.write(f"Total produk: {len(df)}")
            
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download Data Produk (CSV)",
                data=csv,
                file_name=f"produk_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        else:
            st.info("Tidak ada data untuk di-export")

def import_products_from_excel(df):
    """Import products from Excel dataframe"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    success_count = 0
    errors = []
    
    required_columns = ['Nama', 'Kategori', 'Harga Beli', 'Harga Jual']
    
    # Check required columns
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        errors.append(f"Kolom yang diperlukan tidak ada: {', '.join(missing_columns)}")
        return 0, errors
    
    for index, row in df.iterrows():
        try:
            name = str(row['Nama']).strip()
            category = str(row['Kategori']).strip()
            barcode = str(row.get('Barcode', '')).strip() or None
            buy_price = float(row['Harga Beli'])
            sell_price = float(row['Harga Jual'])
            stock = int(row.get('Stok', 0))
            reorder_level = int(row.get('Min Stok', 10))
            description = str(row.get('Deskripsi', '')).strip()
            
            if not name or not category:
                errors.append(f"Baris {index + 2}: Nama dan kategori harus diisi")
                continue
            
            # Generate barcode if not provided
            if not barcode:
                cursor.execute("SELECT MAX(id) FROM products")
                max_id = cursor.fetchone()[0] or 0
                barcode = f"IMP{max_id + success_count + 1:06d}"
            
            cursor.execute('''
                INSERT INTO products (name, category, barcode, buy_price, sell_price, stock, reorder_level, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (name, category, barcode, buy_price, sell_price, stock, reorder_level, description))
            
            success_count += 1
            
        except Exception as e:
            errors.append(f"Baris {index + 2}: {str(e)}")
    
    conn.commit()
    conn.close()
    
    return success_count, errors

def get_categories():
    """Get list of product categories"""
    default_categories = [
        "Snack", "Minuman", "Frozen Food", "Oleh-oleh Khas", 
        "Kerajinan", "Tekstil", "Makanan Kering", "Lainnya"
    ]
    
    # Get categories from database
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL")
    db_categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    # Combine and remove duplicates while preserving order
    all_categories = []
    for cat in default_categories + db_categories:
        if cat not in all_categories:
            all_categories.append(cat)
    
    return all_categories
