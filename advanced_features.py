import streamlit as st
import sqlite3
from datetime import datetime, date
import pandas as pd

def create_advanced_tables():
    """Create tables for advanced POS features"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Suppliers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact_person TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Purchase orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS purchase_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            order_number TEXT UNIQUE NOT NULL,
            order_date DATE DEFAULT CURRENT_DATE,
            expected_date DATE,
            total_amount REAL DEFAULT 0,
            status TEXT DEFAULT 'pending', -- pending, received, completed, cancelled
            notes TEXT,
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (supplier_id) REFERENCES suppliers (id),
            FOREIGN KEY (created_by) REFERENCES users (id)
        )
    ''')
    
    # Purchase order items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS purchase_order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            po_id INTEGER,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_price REAL NOT NULL,
            received_quantity INTEGER DEFAULT 0,
            FOREIGN KEY (po_id) REFERENCES purchase_orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Product expiry tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_batches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            batch_number TEXT NOT NULL,
            expiry_date DATE,
            quantity INTEGER NOT NULL DEFAULT 0,
            cost_price REAL NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Employee targets and commissions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employee_targets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            month INTEGER,
            year INTEGER,
            target_amount REAL DEFAULT 0,
            achieved_amount REAL DEFAULT 0,
            commission_rate REAL DEFAULT 0, -- percentage
            commission_earned REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Store branches/outlets
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS outlets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT,
            phone TEXT,
            manager_id INTEGER,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (manager_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def supplier_management():
    """Supplier management interface"""
    st.subheader("🏭 Manajemen Supplier")
    
    create_advanced_tables()
    
    # Add new supplier
    with st.expander("➕ Tambah Supplier Baru"):
        with st.form("add_supplier"):
            col1, col2 = st.columns(2)
            with col1:
                supplier_name = st.text_input("Nama Supplier *")
                contact_person = st.text_input("Contact Person")
                phone = st.text_input("No. Telepon")
            with col2:
                email = st.text_input("Email")
                address = st.text_area("Alamat")
            
            if st.form_submit_button("💾 Simpan Supplier"):
                if supplier_name:
                    conn = sqlite3.connect('inventory_pos.db')
                    cursor = conn.cursor()
                    
                    cursor.execute('''
                        INSERT INTO suppliers (name, contact_person, phone, email, address)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (supplier_name, contact_person, phone, email, address))
                    
                    conn.commit()
                    conn.close()
                    
                    st.success("✅ Supplier berhasil ditambahkan!")
                    st.rerun()
                else:
                    st.error("Nama supplier harus diisi!")
    
    # List suppliers
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM suppliers ORDER BY created_at DESC")
    suppliers = cursor.fetchall()
    conn.close()
    
    if suppliers:
        st.subheader("📋 Daftar Supplier")
        for supplier in suppliers:
            id, name, contact_person, phone, email, address, is_active, created_at = supplier
            
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                
                with col1:
                    status = "🟢 Aktif" if is_active else "🔴 Nonaktif"
                    st.write(f"**{name}** ({status})")
                    if contact_person:
                        st.caption(f"👤 {contact_person}")
                
                with col2:
                    if phone:
                        st.write(f"📱 {phone}")
                    if email:
                        st.caption(f"📧 {email}")
                
                with col3:
                    if address:
                        st.write(f"📍 {address}")
                
                with col4:
                    if st.button("🛒 PO", key=f"po_{id}"):
                        st.session_state.create_po_supplier = id
                        st.session_state.create_po_supplier_name = name
                
                st.divider()

def purchase_order_management():
    """Purchase order management"""
    st.subheader("🛒 Purchase Order (PO)")
    
    create_advanced_tables()
    
    # Create new PO if supplier selected
    if st.session_state.get('create_po_supplier'):
        st.info(f"🏭 Membuat PO untuk: {st.session_state.get('create_po_supplier_name')}")
        
        with st.form("create_po"):
            col1, col2 = st.columns(2)
            with col1:
                po_number = st.text_input("Nomor PO", value=f"PO{datetime.now().strftime('%Y%m%d%H%M')}")
                order_date = st.date_input("Tanggal Order", value=date.today())
            with col2:
                expected_date = st.date_input("Tanggal Diharapkan")
                notes = st.text_area("Catatan PO")
            
            # Product selection
            st.subheader("Pilih Produk")
            
            # Get products
            conn = sqlite3.connect('inventory_pos.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, buy_price FROM products ORDER BY name")
            products = cursor.fetchall()
            conn.close()
            
            if products:
                selected_products = []
                for product in products:
                    product_id, product_name, buy_price = product
                    
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                    with col1:
                        st.write(product_name)
                    with col2:
                        qty = st.number_input("Qty", min_value=0, key=f"po_qty_{product_id}")
                    with col3:
                        price = st.number_input("Harga", min_value=0.0, value=buy_price, key=f"po_price_{product_id}")
                    with col4:
                        if qty > 0:
                            total = qty * price
                            st.write(f"Rp {total:,.0f}")
                            selected_products.append((product_id, qty, price, total))
                
                if selected_products and st.form_submit_button("📦 Buat PO"):
                    conn = sqlite3.connect('inventory_pos.db')
                    cursor = conn.cursor()
                    
                    try:
                        # Calculate total
                        total_amount = sum(item[3] for item in selected_products)
                        
                        # Insert PO
                        cursor.execute('''
                            INSERT INTO purchase_orders 
                            (supplier_id, order_number, order_date, expected_date, total_amount, notes, created_by)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (st.session_state.create_po_supplier, po_number, order_date, 
                              expected_date, total_amount, notes, st.session_state.user_id))
                        
                        po_id = cursor.lastrowid
                        
                        # Insert PO items
                        for product_id, qty, price, total in selected_products:
                            cursor.execute('''
                                INSERT INTO purchase_order_items (po_id, product_id, quantity, unit_price, total_price)
                                VALUES (?, ?, ?, ?, ?)
                            ''', (po_id, product_id, qty, price, total))
                        
                        conn.commit()
                        conn.close()
                        
                        st.success(f"✅ PO {po_number} berhasil dibuat!")
                        del st.session_state.create_po_supplier
                        del st.session_state.create_po_supplier_name
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
                        conn.close()
            
            if st.form_submit_button("❌ Batal"):
                del st.session_state.create_po_supplier
                del st.session_state.create_po_supplier_name
                st.rerun()
    
    # List existing POs
    st.subheader("📋 Daftar Purchase Orders")
    
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT po.*, s.name as supplier_name, u.username
        FROM purchase_orders po
        LEFT JOIN suppliers s ON po.supplier_id = s.id
        LEFT JOIN users u ON po.created_by = u.id
        ORDER BY po.created_at DESC
    ''')
    pos = cursor.fetchall()
    conn.close()
    
    if pos:
        for po in pos:
            id, supplier_id, order_number, order_date, expected_date, total_amount, status, notes, created_by, created_at, supplier_name, username = po
            
            with st.container():
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    status_color = {
                        'pending': '🟡',
                        'received': '🔵', 
                        'completed': '🟢',
                        'cancelled': '🔴'
                    }
                    st.write(f"**{order_number}** {status_color.get(status, '⚪')} {status.title()}")
                    st.caption(f"Supplier: {supplier_name}")
                
                with col2:
                    st.write(f"📅 {order_date}")
                    if expected_date:
                        st.caption(f"Target: {expected_date}")
                
                with col3:
                    st.metric("Total", f"Rp {total_amount:,.0f}")
                    st.caption(f"By: {username}")
                
                with col4:
                    if status == 'pending':
                        if st.button("✅ Terima", key=f"receive_{id}"):
                            # Update status and stock
                            conn = sqlite3.connect('inventory_pos.db')
                            cursor = conn.cursor()
                            
                            # Get PO items
                            cursor.execute('''
                                SELECT product_id, quantity FROM purchase_order_items WHERE po_id = ?
                            ''', (id,))
                            po_items = cursor.fetchall()
                            
                            # Update stock
                            for product_id, quantity in po_items:
                                cursor.execute('''
                                    UPDATE products SET stock = stock + ? WHERE id = ?
                                ''', (quantity, product_id))
                            
                            # Update PO status
                            cursor.execute('''
                                UPDATE purchase_orders SET status = 'completed' WHERE id = ?
                            ''', (id,))
                            
                            conn.commit()
                            conn.close()
                            
                            st.success("✅ PO berhasil diterima dan stok diperbarui!")
                            st.rerun()
                
                if notes:
                    st.info(f"📝 {notes}")
                
                st.divider()
    else:
        st.info("Belum ada purchase order")

def expiry_management():
    """Product expiry date management"""
    st.subheader("📅 Manajemen Tanggal Kedaluwarsa")
    
    create_advanced_tables()
    
    # Add batch with expiry
    with st.expander("➕ Tambah Batch Produk"):
        conn = sqlite3.connect('inventory_pos.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM products ORDER BY name")
        products = cursor.fetchall()
        conn.close()
        
        if products:
            with st.form("add_batch"):
                product_options = {p[0]: p[1] for p in products}
                
                col1, col2 = st.columns(2)
                with col1:
                    selected_product = st.selectbox("Produk", options=list(product_options.keys()),
                                                  format_func=lambda x: product_options[x])
                    batch_number = st.text_input("Nomor Batch")
                    quantity = st.number_input("Jumlah", min_value=1)
                
                with col2:
                    expiry_date = st.date_input("Tanggal Kedaluwarsa")
                    cost_price = st.number_input("Harga Beli", min_value=0.0)
                
                if st.form_submit_button("💾 Simpan Batch"):
                    conn = sqlite3.connect('inventory_pos.db')
                    cursor = conn.cursor()
                    
                    cursor.execute('''
                        INSERT INTO product_batches (product_id, batch_number, expiry_date, quantity, cost_price)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (selected_product, batch_number, expiry_date, quantity, cost_price))
                    
                    conn.commit()
                    conn.close()
                    
                    st.success("✅ Batch produk berhasil ditambahkan!")
                    st.rerun()
    
    # Show expiry alerts
    st.subheader("⚠️ Peringatan Kedaluwarsa")
    
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Get products expiring within 30 days
    cursor.execute('''
        SELECT pb.*, p.name
        FROM product_batches pb
        JOIN products p ON pb.product_id = p.id
        WHERE pb.expiry_date <= DATE('now', '+30 days')
        AND pb.quantity > 0
        ORDER BY pb.expiry_date ASC
    ''')
    expiring_products = cursor.fetchall()
    conn.close()
    
    if expiring_products:
        for batch in expiring_products:
            id, product_id, batch_number, expiry_date, quantity, cost_price, created_at, product_name = batch
            
            # Calculate days until expiry
            from datetime import datetime
            exp_date = datetime.strptime(expiry_date, '%Y-%m-%d').date()
            days_left = (exp_date - date.today()).days
            
            if days_left < 0:
                alert_type = "error"
                alert_text = f"❌ KEDALUWARSA {abs(days_left)} hari lalu"
            elif days_left <= 7:
                alert_type = "error" 
                alert_text = f"🚨 {days_left} hari lagi"
            elif days_left <= 14:
                alert_type = "warning"
                alert_text = f"⚠️ {days_left} hari lagi"
            else:
                alert_type = "info"
                alert_text = f"ℹ️ {days_left} hari lagi"
            
            getattr(st, alert_type)(f"**{product_name}** - Batch: {batch_number} - {alert_text} - Qty: {quantity}")
    else:
        st.success("✅ Tidak ada produk yang akan kedaluwarsa dalam 30 hari ke depan")

def multi_outlet_management():
    """Multi-outlet/branch management"""
    st.subheader("🏬 Manajemen Multi Cabang")
    
    create_advanced_tables()
    
    # Add outlet
    with st.expander("➕ Tambah Cabang Baru"):
        with st.form("add_outlet"):
            col1, col2 = st.columns(2)
            with col1:
                outlet_name = st.text_input("Nama Cabang *")
                address = st.text_area("Alamat")
            with col2:
                phone = st.text_input("No. Telepon")
                
                # Get users for manager selection
                conn = sqlite3.connect('inventory_pos.db')
                cursor = conn.cursor()
                cursor.execute("SELECT id, fullname, username FROM users WHERE role IN ('admin', 'sales')")
                users = cursor.fetchall()
                conn.close()
                
                if users:
                    manager_options = {u[0]: f"{u[1] or u[2]} ({u[2]})" for u in users}
                    manager_id = st.selectbox("Manager", options=list(manager_options.keys()),
                                            format_func=lambda x: manager_options[x])
                else:
                    manager_id = None
                    st.info("Tidak ada user untuk dijadikan manager")
            
            if st.form_submit_button("💾 Simpan Cabang"):
                if outlet_name:
                    conn = sqlite3.connect('inventory_pos.db')
                    cursor = conn.cursor()
                    
                    cursor.execute('''
                        INSERT INTO outlets (name, address, phone, manager_id)
                        VALUES (?, ?, ?, ?)
                    ''', (outlet_name, address, phone, manager_id))
                    
                    conn.commit()
                    conn.close()
                    
                    st.success("✅ Cabang berhasil ditambahkan!")
                    st.rerun()
                else:
                    st.error("Nama cabang harus diisi!")
    
    # List outlets
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT o.*, u.fullname, u.username
        FROM outlets o
        LEFT JOIN users u ON o.manager_id = u.id
        ORDER BY o.created_at DESC
    ''')
    outlets = cursor.fetchall()
    conn.close()
    
    if outlets:
        st.subheader("🏪 Daftar Cabang")
        for outlet in outlets:
            id, name, address, phone, manager_id, is_active, created_at, manager_fullname, manager_username = outlet
            
            with st.container():
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    status = "🟢 Aktif" if is_active else "🔴 Nonaktif"
                    st.write(f"**{name}** ({status})")
                
                with col2:
                    if address:
                        st.write(f"📍 {address}")
                    if phone:
                        st.caption(f"📱 {phone}")
                
                with col3:
                    if manager_fullname or manager_username:
                        st.write(f"👤 {manager_fullname or manager_username}")
                        st.caption(f"Manager: {manager_username}")
                
                with col4:
                    if st.button("📊 Laporan", key=f"report_{id}"):
                        st.info(f"Laporan untuk {name} (Coming Soon)")
                
                st.divider()
    else:
        st.info("Belum ada cabang yang terdaftar")

def advanced_features_page():
    """Main page for advanced POS features"""
    st.title("⚡ Fitur Lanjutan POS")
    
    tabs = st.tabs([
        "🏭 Supplier & PO", 
        "📅 Expiry Management",
        "🏬 Multi Cabang",
        "💼 Target & Komisi"
    ])
    
    with tabs[0]:
        subtab1, subtab2 = st.tabs(["Supplier", "Purchase Order"])
        with subtab1:
            supplier_management()
        with subtab2:
            purchase_order_management()
    
    with tabs[1]:
        expiry_management()
    
    with tabs[2]:
        multi_outlet_management()
    
    with tabs[3]:
        st.subheader("💼 Target & Komisi Karyawan")
        st.info("🚧 Fitur ini sedang dalam pengembangan")

# Initialize advanced tables when module is imported
if __name__ == "__main__":
    create_advanced_tables()