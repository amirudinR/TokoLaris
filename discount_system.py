import streamlit as st
import sqlite3
from datetime import datetime, date
from typing import Dict, List, Optional

def create_discount_tables():
    """Create discount and promotion tables"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Discount types table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS discount_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL, -- 'percentage', 'fixed', 'buy_x_get_y'
            value REAL NOT NULL,
            min_amount REAL DEFAULT 0,
            max_discount REAL DEFAULT 0,
            start_date DATE,
            end_date DATE,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Customer discount table (for member pricing)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customer_discounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            discount_type_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers (id),
            FOREIGN KEY (discount_type_id) REFERENCES discount_types (id)
        )
    ''')
    
    # Transaction discounts (applied discounts log)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transaction_discounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id INTEGER,
            discount_type_id INTEGER,
            discount_amount REAL,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (transaction_id) REFERENCES transactions (id),
            FOREIGN KEY (discount_type_id) REFERENCES discount_types (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_available_discounts():
    """Get all active discount types"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    today = date.today()
    cursor.execute('''
        SELECT * FROM discount_types 
        WHERE is_active = 1 
        AND (start_date IS NULL OR start_date <= ?) 
        AND (end_date IS NULL OR end_date >= ?)
        ORDER BY name
    ''', (today, today))
    
    discounts = cursor.fetchall()
    conn.close()
    
    return discounts

def calculate_discount(subtotal: float, discount_type: tuple) -> float:
    """Calculate discount amount based on discount type"""
    discount_id, name, disc_type, value, min_amount, max_discount, start_date, end_date, is_active, created_at = discount_type
    
    if subtotal < min_amount:
        return 0
    
    if disc_type == 'percentage':
        discount = subtotal * (value / 100)
        if max_discount > 0:
            discount = min(discount, max_discount)
        return discount
    elif disc_type == 'fixed':
        return min(value, subtotal)
    
    return 0

def discount_interface(subtotal: float):
    """Discount selection interface for POS"""
    st.subheader("🎯 Diskon & Promo")
    
    # Initialize discount session state
    if 'applied_discount' not in st.session_state:
        st.session_state.applied_discount = None
    
    # Get available discounts
    discounts = get_available_discounts()
    
    if not discounts:
        st.info("Tidak ada diskon tersedia saat ini")
        return 0, None
    
    # Discount selection
    discount_options = ["Tidak ada diskon"] + [f"{d[1]} - {d[2].title()} {d[3]}{'%' if d[2] == 'percentage' else ''}" for d in discounts]
    
    selected_discount_idx = st.selectbox(
        "Pilih Diskon:",
        range(len(discount_options)),
        format_func=lambda x: discount_options[x],
        key="discount_selector"
    )
    
    if selected_discount_idx == 0:
        st.session_state.applied_discount = None
        return 0, None
    
    # Calculate discount
    selected_discount = discounts[selected_discount_idx - 1]
    discount_amount = calculate_discount(subtotal, selected_discount)
    
    if discount_amount > 0:
        st.session_state.applied_discount = {
            'type': selected_discount,
            'amount': discount_amount
        }
        
        # Display discount info
        col1, col2 = st.columns(2)
        with col1:
            st.success(f"✅ Diskon diterapkan: {selected_discount[1]}")
        with col2:
            st.info(f"💰 Hemat: Rp {discount_amount:,.0f}")
        
        return discount_amount, selected_discount
    else:
        st.warning(f"❌ Minimum pembelian Rp {selected_discount[4]:,.0f} untuk diskon ini")
        st.session_state.applied_discount = None
        return 0, None

def discount_management_page():
    """Admin page for managing discounts"""
    st.subheader("🎯 Manajemen Diskon & Promo")
    
    # Create tables if not exist
    create_discount_tables()
    
    # Add new discount
    with st.expander("➕ Tambah Diskon Baru", expanded=False):
        with st.form("add_discount"):
            col1, col2 = st.columns(2)
            
            with col1:
                discount_name = st.text_input("Nama Diskon *", placeholder="Diskon Member 10%")
                discount_type = st.selectbox("Jenis Diskon *", ["percentage", "fixed"])
                discount_value = st.number_input(
                    "Nilai Diskon *", 
                    min_value=0.0, 
                    help="Persentase (1-100) atau nilai tetap (Rupiah)"
                )
            
            with col2:
                min_amount = st.number_input("Minimum Pembelian", min_value=0.0, value=0.0)
                max_discount = st.number_input("Maksimal Diskon (0 = unlimited)", min_value=0.0, value=0.0)
                
                col_date1, col_date2 = st.columns(2)
                with col_date1:
                    start_date = st.date_input("Tanggal Mulai", value=None)
                with col_date2:
                    end_date = st.date_input("Tanggal Berakhir", value=None)
            
            if st.form_submit_button("💾 Simpan Diskon"):
                if discount_name and discount_value > 0:
                    conn = sqlite3.connect('inventory_pos.db')
                    cursor = conn.cursor()
                    
                    cursor.execute('''
                        INSERT INTO discount_types (name, type, value, min_amount, max_discount, start_date, end_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (discount_name, discount_type, discount_value, min_amount, max_discount, start_date, end_date))
                    
                    conn.commit()
                    conn.close()
                    
                    st.success("✅ Diskon berhasil ditambahkan!")
                    st.rerun()
                else:
                    st.error("Nama diskon dan nilai harus diisi!")
    
    # List existing discounts
    st.subheader("📋 Daftar Diskon")
    
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM discount_types ORDER BY created_at DESC")
    discounts = cursor.fetchall()
    conn.close()
    
    if discounts:
        for discount in discounts:
            discount_id, name, disc_type, value, min_amount, max_discount, start_date, end_date, is_active, created_at = discount
            
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                
                with col1:
                    status = "🟢 Aktif" if is_active else "🔴 Nonaktif"
                    st.write(f"**{name}** ({status})")
                    st.caption(f"Jenis: {disc_type.title()} - Nilai: {value}{'%' if disc_type == 'percentage' else ''}")
                
                with col2:
                    if min_amount > 0:
                        st.write(f"Min: Rp {min_amount:,.0f}")
                    if max_discount > 0:
                        st.write(f"Max: Rp {max_discount:,.0f}")
                
                with col3:
                    if start_date:
                        st.write(f"📅 {start_date}")
                    if end_date:
                        st.write(f"⏰ s/d {end_date}")
                
                with col4:
                    # Toggle active status
                    if st.button("🔄" if is_active else "▶️", key=f"toggle_{discount_id}"):
                        conn = sqlite3.connect('inventory_pos.db')
                        cursor = conn.cursor()
                        cursor.execute("UPDATE discount_types SET is_active = ? WHERE id = ?", (not is_active, discount_id))
                        conn.commit()
                        conn.close()
                        st.rerun()
                
                st.divider()
    else:
        st.info("Belum ada diskon yang dibuat")
    
    # Discount usage statistics
    st.subheader("📊 Statistik Penggunaan Diskon")
    
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT dt.name, COUNT(td.id) as usage_count, SUM(td.discount_amount) as total_discount
        FROM discount_types dt
        LEFT JOIN transaction_discounts td ON dt.id = td.discount_type_id
        GROUP BY dt.id, dt.name
        ORDER BY usage_count DESC
    ''')
    
    stats = cursor.fetchall()
    conn.close()
    
    if stats:
        for stat in stats:
            name, count, total = stat
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Diskon", name)
            with col2:
                st.metric("Digunakan", f"{count or 0}x")
            with col3:
                st.metric("Total Hemat", f"Rp {total or 0:,.0f}")
    else:
        st.info("Belum ada data penggunaan diskon")

# Initialize discount tables when module is imported
if __name__ == "__main__":
    create_discount_tables()