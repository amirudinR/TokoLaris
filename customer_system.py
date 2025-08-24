import streamlit as st
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional

def create_customer_tables():
    """Create customer and loyalty tables"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Customers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT UNIQUE,
            address TEXT,
            birthday DATE,
            loyalty_points INTEGER DEFAULT 0,
            total_spent REAL DEFAULT 0,
            visit_count INTEGER DEFAULT 0,
            last_visit DATE,
            member_since DATE DEFAULT CURRENT_DATE,
            is_active BOOLEAN DEFAULT 1,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Loyalty transactions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS loyalty_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            transaction_id INTEGER,
            points_earned INTEGER DEFAULT 0,
            points_used INTEGER DEFAULT 0,
            point_balance INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers (id),
            FOREIGN KEY (transaction_id) REFERENCES transactions (id)
        )
    ''')
    
    # Loyalty rules table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS loyalty_rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rule_name TEXT NOT NULL,
            earn_ratio REAL DEFAULT 1.0, -- points per rupiah spent
            min_spend REAL DEFAULT 0,
            bonus_points INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert default loyalty rule if not exists
    cursor.execute("SELECT COUNT(*) FROM loyalty_rules")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO loyalty_rules (rule_name, earn_ratio, min_spend)
            VALUES ('Default Rule', 0.01, 10000)
        ''')  # 1 point per 100 rupiah spent, minimum 10k
    
    conn.commit()
    conn.close()

def search_customer(search_term: str = ""):
    """Search customers by name or phone"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    if search_term:
        cursor.execute('''
            SELECT * FROM customers 
            WHERE (name LIKE ? OR phone LIKE ?) AND is_active = 1
            ORDER BY name
        ''', (f"%{search_term}%", f"%{search_term}%"))
    else:
        cursor.execute("SELECT * FROM customers WHERE is_active = 1 ORDER BY name LIMIT 50")
    
    customers = cursor.fetchall()
    conn.close()
    return customers

def add_customer(name: str, phone: str = "", email: str = "", address: str = "", birthday = None, notes: str = ""):
    """Add new customer"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO customers (name, phone, email, address, birthday, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, phone, email, address, birthday, notes))
        
        customer_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return customer_id, True
    except sqlite3.IntegrityError:
        conn.close()
        return None, False

def update_customer_stats(customer_id: int, transaction_amount: float):
    """Update customer statistics after purchase"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Update customer stats
    cursor.execute('''
        UPDATE customers 
        SET total_spent = total_spent + ?, 
            visit_count = visit_count + 1,
            last_visit = CURRENT_DATE
        WHERE id = ?
    ''', (transaction_amount, customer_id))
    
    # Calculate loyalty points
    cursor.execute("SELECT earn_ratio, min_spend FROM loyalty_rules WHERE is_active = 1 LIMIT 1")
    rule = cursor.fetchone()
    
    if rule and transaction_amount >= rule[1]:
        points_earned = int(transaction_amount * rule[0])
        
        # Update customer points
        cursor.execute('''
            UPDATE customers 
            SET loyalty_points = loyalty_points + ?
            WHERE id = ?
        ''', (points_earned, customer_id))
        
        conn.commit()
        conn.close()
        return points_earned
    
    conn.commit()
    conn.close()
    return 0

def customer_interface():
    """Customer selection interface for POS"""
    st.subheader("👥 Data Pelanggan")
    
    # Initialize customer session state
    if 'selected_customer' not in st.session_state:
        st.session_state.selected_customer = None
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        # Customer search
        search_term = st.text_input(
            "🔍 Cari Pelanggan", 
            placeholder="Nama atau nomor telepon",
            key="customer_search"
        )
    
    with col2:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    with col3:
        guest_checkout = st.checkbox("Guest (Tamu)", key="guest_checkout")
    
    if guest_checkout:
        st.session_state.selected_customer = None
        st.info("💁 Checkout sebagai tamu")
        return None
    
    # Search results
    customers = search_customer(search_term)
    
    if customers:
        # Customer selection
        customer_options = ["Pilih pelanggan..."] + [f"{c[1]} - {c[3] or 'No Phone'} (Poin: {c[6]})" for c in customers]
        
        selected_idx = st.selectbox(
            "Pelanggan:",
            range(len(customer_options)),
            format_func=lambda x: customer_options[x],
            key="customer_selector"
        )
        
        if selected_idx > 0:
            selected_customer = customers[selected_idx - 1]
            st.session_state.selected_customer = selected_customer
            
            # Display customer info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.success(f"✅ {selected_customer[1]}")
            with col2:
                st.info(f"🎯 Poin: {selected_customer[6]}")
            with col3:
                st.info(f"💰 Total: Rp {selected_customer[7]:,.0f}")
            
            return selected_customer
    else:
        if search_term:
            st.warning(f"Pelanggan '{search_term}' tidak ditemukan")
    
    # Quick add customer
    with st.expander("➕ Tambah Pelanggan Baru"):
        with st.form("quick_add_customer"):
            col1, col2 = st.columns(2)
            with col1:
                new_name = st.text_input("Nama *")
                new_phone = st.text_input("No. Telepon")
            with col2:
                new_email = st.text_input("Email")
                new_birthday = st.date_input("Tanggal Lahir", value=None)
            
            if st.form_submit_button("💾 Simpan"):
                if new_name:
                    customer_id, success = add_customer(new_name, new_phone, new_email, "", new_birthday)
                    if success:
                        st.success(f"✅ Pelanggan {new_name} berhasil ditambahkan!")
                        st.rerun()
                    else:
                        st.error("❌ No. telepon sudah terdaftar!")
                else:
                    st.error("Nama pelanggan harus diisi!")
    
    return None

def customer_management_page():
    """Admin page for customer management"""
    st.subheader("👥 Manajemen Pelanggan")
    
    # Create tables if not exist
    create_customer_tables()
    
    # Customer statistics
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Get customer stats
    cursor.execute("SELECT COUNT(*) FROM customers WHERE is_active = 1")
    total_customers = cursor.fetchone()[0]
    
    cursor.execute("SELECT SUM(total_spent) FROM customers WHERE is_active = 1")
    total_spent = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT SUM(loyalty_points) FROM customers WHERE is_active = 1")
    total_points = cursor.fetchone()[0] or 0
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Pelanggan", total_customers)
    with col2:
        st.metric("Total Pembelian", f"Rp {total_spent:,.0f}")
    with col3:
        st.metric("Total Poin", f"{total_points:,}")
    with col4:
        avg_spent = total_spent / total_customers if total_customers > 0 else 0
        st.metric("Rata-rata per Pelanggan", f"Rp {avg_spent:,.0f}")
    
    st.divider()
    
    # Customer list with search
    col1, col2 = st.columns([3, 1])
    with col1:
        search_term = st.text_input("🔍 Cari Pelanggan", placeholder="Nama atau telepon")
    with col2:
        show_inactive = st.checkbox("Tampilkan yang nonaktif")
    
    # Get customers
    if show_inactive:
        cursor.execute('''
            SELECT * FROM customers 
            WHERE name LIKE ? OR phone LIKE ?
            ORDER BY created_at DESC
        ''', (f"%{search_term}%", f"%{search_term}%"))
    else:
        cursor.execute('''
            SELECT * FROM customers 
            WHERE (name LIKE ? OR phone LIKE ?) AND is_active = 1
            ORDER BY created_at DESC
        ''', (f"%{search_term}%", f"%{search_term}%"))
    
    customers = cursor.fetchall()
    conn.close()
    
    # Display customers
    if customers:
        st.subheader(f"📋 Daftar Pelanggan ({len(customers)})")
        
        for customer in customers:
            id, name, email, phone, address, birthday, points, total_spent, visit_count, last_visit, member_since, is_active, notes, created_at = customer
            
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                
                with col1:
                    status = "🟢" if is_active else "🔴"
                    st.write(f"**{status} {name}**")
                    if phone:
                        st.caption(f"📱 {phone}")
                    if email:
                        st.caption(f"📧 {email}")
                
                with col2:
                    st.metric("Poin Loyalti", points)
                    st.caption(f"Member sejak: {member_since}")
                
                with col3:
                    st.metric("Total Belanja", f"Rp {total_spent:,.0f}")
                    st.caption(f"Kunjungan: {visit_count}x")
                    if last_visit:
                        st.caption(f"Terakhir: {last_visit}")
                
                with col4:
                    if st.button("✏️ Edit", key=f"edit_{id}"):
                        st.session_state.edit_customer_id = id
                    
                    # Toggle active status
                    new_status = not is_active
                    action = "Aktifkan" if new_status else "Nonaktifkan"
                    if st.button(f"{'▶️' if new_status else '⏸️'} {action}", key=f"toggle_{id}"):
                        conn = sqlite3.connect('inventory_pos.db')
                        cursor = conn.cursor()
                        cursor.execute("UPDATE customers SET is_active = ? WHERE id = ?", (new_status, id))
                        conn.commit()
                        conn.close()
                        st.rerun()
                
                if notes:
                    st.info(f"📝 Catatan: {notes}")
                
                st.divider()
    else:
        st.info("Tidak ada pelanggan ditemukan")
    
    # Loyalty rules management
    st.subheader("🎯 Pengaturan Program Loyalti")
    
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM loyalty_rules WHERE is_active = 1 LIMIT 1")
    current_rule = cursor.fetchone()
    conn.close()
    
    with st.form("loyalty_rules"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            earn_ratio = st.number_input(
                "Poin per Rupiah",
                min_value=0.0001,
                max_value=1.0,
                value=current_rule[2] if current_rule else 0.01,
                step=0.001,
                format="%.4f",
                help="Berapa poin yang didapat per 1 rupiah belanja"
            )
        
        with col2:
            min_spend = st.number_input(
                "Minimum Belanja (Rp)",
                min_value=0.0,
                value=current_rule[3] if current_rule else 10000.0,
                step=1000.0,
                help="Minimum pembelian untuk mendapat poin"
            )
        
        with col3:
            bonus_points = st.number_input(
                "Bonus Poin",
                min_value=0,
                value=current_rule[4] if current_rule else 0,
                help="Bonus poin untuk setiap transaksi"
            )
        
        if st.form_submit_button("💾 Update Aturan Loyalti"):
            conn = sqlite3.connect('inventory_pos.db')
            cursor = conn.cursor()
            
            # Deactivate old rules
            cursor.execute("UPDATE loyalty_rules SET is_active = 0")
            
            # Add new rule
            cursor.execute('''
                INSERT INTO loyalty_rules (rule_name, earn_ratio, min_spend, bonus_points)
                VALUES (?, ?, ?, ?)
            ''', (f"Rule {datetime.now().strftime('%Y%m%d_%H%M')}", earn_ratio, min_spend, bonus_points))
            
            conn.commit()
            conn.close()
            
            st.success("✅ Aturan loyalti berhasil diperbarui!")
            st.rerun()

# Initialize customer tables when module is imported
if __name__ == "__main__":
    create_customer_tables()