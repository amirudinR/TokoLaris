import streamlit as st
import sqlite3
from datetime import datetime, date
from typing import Dict, List, Tuple

def create_cash_management_tables():
    """Create cash management tables"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Cash drawer table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cash_drawer (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            shift_start TIMESTAMP,
            shift_end TIMESTAMP,
            opening_balance REAL DEFAULT 0,
            closing_balance REAL DEFAULT 0,
            expected_balance REAL DEFAULT 0,
            actual_balance REAL DEFAULT 0,
            variance REAL DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Cash transactions table (cash in/out)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cash_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drawer_id INTEGER,
            user_id INTEGER,
            type TEXT NOT NULL, -- 'cash_in', 'cash_out', 'sale', 'return'
            amount REAL NOT NULL,
            reason TEXT,
            reference_transaction_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (drawer_id) REFERENCES cash_drawer (id),
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (reference_transaction_id) REFERENCES transactions (id)
        )
    ''')
    
    # Denominations table (for counting)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cash_denominations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drawer_id INTEGER,
            denomination REAL NOT NULL, -- 100000, 50000, 20000, etc.
            count INTEGER NOT NULL DEFAULT 0,
            total_value REAL NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (drawer_id) REFERENCES cash_drawer (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_active_shift(user_id: int):
    """Get active shift for user"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM cash_drawer 
        WHERE user_id = ? AND is_active = 1 
        ORDER BY created_at DESC LIMIT 1
    ''', (user_id,))
    
    shift = cursor.fetchone()
    conn.close()
    return shift

def start_shift(user_id: int, opening_balance: float, notes: str = ""):
    """Start a new shift"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Close any active shifts first
    cursor.execute('''
        UPDATE cash_drawer 
        SET is_active = 0, shift_end = CURRENT_TIMESTAMP 
        WHERE user_id = ? AND is_active = 1
    ''', (user_id,))
    
    # Start new shift
    cursor.execute('''
        INSERT INTO cash_drawer (user_id, shift_start, opening_balance, expected_balance, notes)
        VALUES (?, CURRENT_TIMESTAMP, ?, ?, ?)
    ''', (user_id, opening_balance, opening_balance, notes))
    
    drawer_id = cursor.lastrowid
    
    # Record opening balance as cash transaction
    cursor.execute('''
        INSERT INTO cash_transactions (drawer_id, user_id, type, amount, reason)
        VALUES (?, ?, 'cash_in', ?, 'Opening Balance')
    ''', (drawer_id, user_id, opening_balance))
    
    conn.commit()
    conn.close()
    return drawer_id

def end_shift(drawer_id: int, actual_balance: float, denominations: Dict[float, int], notes: str = ""):
    """End current shift"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Get expected balance
    cursor.execute('SELECT expected_balance FROM cash_drawer WHERE id = ?', (drawer_id,))
    expected = cursor.fetchone()[0]
    
    variance = actual_balance - expected
    
    # Update shift record
    cursor.execute('''
        UPDATE cash_drawer 
        SET shift_end = CURRENT_TIMESTAMP, 
            actual_balance = ?, 
            closing_balance = ?,
            variance = ?, 
            is_active = 0,
            notes = CASE WHEN notes IS NULL THEN ? ELSE notes || ' | ' || ? END
        WHERE id = ?
    ''', (actual_balance, actual_balance, variance, notes, notes, drawer_id))
    
    # Save denominations
    for denomination, count in denominations.items():
        if count > 0:
            total_value = denomination * count
            cursor.execute('''
                INSERT INTO cash_denominations (drawer_id, denomination, count, total_value)
                VALUES (?, ?, ?, ?)
            ''', (drawer_id, denomination, count, total_value))
    
    conn.commit()
    conn.close()
    return variance

def record_cash_transaction(drawer_id: int, user_id: int, trans_type: str, amount: float, reason: str, ref_transaction_id: int = None):
    """Record cash in/out transaction"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Record transaction
    cursor.execute('''
        INSERT INTO cash_transactions (drawer_id, user_id, type, amount, reason, reference_transaction_id)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (drawer_id, user_id, trans_type, amount, reason, ref_transaction_id))
    
    # Update expected balance
    if trans_type == 'cash_in':
        cursor.execute('''
            UPDATE cash_drawer 
            SET expected_balance = expected_balance + ?
            WHERE id = ?
        ''', (amount, drawer_id))
    elif trans_type == 'cash_out':
        cursor.execute('''
            UPDATE cash_drawer 
            SET expected_balance = expected_balance - ?
            WHERE id = ?
        ''', (amount, drawer_id))
    
    conn.commit()
    conn.close()

def cash_management_interface():
    """Cash management interface for POS"""
    st.subheader("💰 Manajemen Kas")
    
    # Create tables if not exist
    create_cash_management_tables()
    
    user_id = st.session_state.get('user_id')
    if not user_id:
        st.error("User ID tidak ditemukan")
        return
    
    # Check active shift
    active_shift = get_active_shift(user_id)
    
    if not active_shift:
        # No active shift - show start shift interface
        st.info("📋 Belum ada shift aktif. Mulai shift terlebih dahulu.")
        
        with st.form("start_shift"):
            st.subheader("🚀 Mulai Shift")
            
            opening_balance = st.number_input(
                "Saldo Awal Kas (Rp)",
                min_value=0.0,
                value=100000.0,
                step=1000.0,
                help="Jumlah uang tunai di laci kas saat mulai shift"
            )
            
            notes = st.text_area("Catatan (opsional)", placeholder="Catatan untuk shift ini...")
            
            if st.form_submit_button("🚀 Mulai Shift", use_container_width=True):
                drawer_id = start_shift(user_id, opening_balance, notes)
                st.success(f"✅ Shift berhasil dimulai! ID: {drawer_id}")
                st.rerun()
    
    else:
        # Active shift exists
        drawer_id, user_id, shift_start, shift_end, opening_balance, closing_balance, expected_balance, actual_balance, variance, is_active, notes, created_at = active_shift
        
        # Shift info
        st.success(f"✅ Shift Aktif - Mulai: {shift_start[:16]}")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Saldo Awal", f"Rp {opening_balance:,.0f}")
        with col2:
            st.metric("Saldo Seharusnya", f"Rp {expected_balance:,.0f}")
        with col3:
            # Get total cash sales for this shift
            conn = sqlite3.connect('inventory_pos.db')
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*), COALESCE(SUM(total_amount), 0)
                FROM transactions 
                WHERE payment_method = 'Tunai' 
                AND created_at >= ?
            ''', (shift_start,))
            sales_count, sales_total = cursor.fetchone()
            conn.close()
            
            st.metric("Penjualan Tunai", f"{sales_count} transaksi")
            st.caption(f"Total: Rp {sales_total:,.0f}")
        with col4:
            # Quick cash actions
            if st.button("💳 Cash In/Out", use_container_width=True):
                st.session_state.show_cash_inout = True
        
        # Cash In/Out interface
        if st.session_state.get('show_cash_inout'):
            with st.expander("💳 Kas Masuk/Keluar", expanded=True):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("💰 Kas Masuk")
                    with st.form("cash_in"):
                        cash_in_amount = st.number_input("Jumlah (Rp)", min_value=0.0, step=1000.0, key="cash_in_amount")
                        cash_in_reason = st.text_input("Alasan", placeholder="Setor awal, dll", key="cash_in_reason")
                        
                        if st.form_submit_button("➕ Kas Masuk"):
                            if cash_in_amount > 0 and cash_in_reason:
                                record_cash_transaction(drawer_id, user_id, 'cash_in', cash_in_amount, cash_in_reason)
                                st.success(f"✅ Kas masuk Rp {cash_in_amount:,.0f} berhasil dicatat")
                                st.rerun()
                            else:
                                st.error("Jumlah dan alasan harus diisi!")
                
                with col2:
                    st.subheader("💸 Kas Keluar")
                    with st.form("cash_out"):
                        cash_out_amount = st.number_input("Jumlah (Rp)", min_value=0.0, step=1000.0, key="cash_out_amount")
                        cash_out_reason = st.text_input("Alasan", placeholder="Beli supplies, dll", key="cash_out_reason")
                        
                        if st.form_submit_button("➖ Kas Keluar"):
                            if cash_out_amount > 0 and cash_out_reason:
                                if cash_out_amount <= expected_balance:
                                    record_cash_transaction(drawer_id, user_id, 'cash_out', cash_out_amount, cash_out_reason)
                                    st.success(f"✅ Kas keluar Rp {cash_out_amount:,.0f} berhasil dicatat")
                                    st.rerun()
                                else:
                                    st.error("Kas tidak mencukupi!")
                            else:
                                st.error("Jumlah dan alasan harus diisi!")
                
                if st.button("❌ Tutup", key="close_cash_inout"):
                    st.session_state.show_cash_inout = False
                    st.rerun()
        
        # End shift interface
        st.divider()
        
        with st.expander("🔚 Tutup Shift"):
            st.warning("⚠️ Pastikan sudah menghitung kas sebelum menutup shift!")
            
            # Denomination counting
            st.subheader("💵 Hitung Denominasi")
            
            denominations = [100000, 50000, 20000, 10000, 5000, 2000, 1000, 500]
            denom_counts = {}
            total_counted = 0
            
            col_count = 4
            cols = st.columns(col_count)
            
            for i, denom in enumerate(denominations):
                with cols[i % col_count]:
                    count = st.number_input(
                        f"Rp {denom:,}",
                        min_value=0,
                        step=1,
                        key=f"denom_{denom}"
                    )
                    denom_counts[denom] = count
                    total_counted += denom * count
                    if count > 0:
                        st.caption(f"= Rp {denom * count:,}")
            
            st.metric("Total Terhitung", f"Rp {total_counted:,.0f}")
            
            # Manual actual balance input (in case of different counting)
            actual_balance_input = st.number_input(
                "Saldo Aktual (Rp)",
                value=total_counted,
                help="Bisa berbeda dari hitungan denominasi jika ada koin, dll"
            )
            
            variance_preview = actual_balance_input - expected_balance
            if variance_preview != 0:
                if variance_preview > 0:
                    st.success(f"📈 Selisih Lebih: Rp {variance_preview:,.0f}")
                else:
                    st.error(f"📉 Selisih Kurang: Rp {abs(variance_preview):,.0f}")
            else:
                st.info("✅ Saldo sesuai!")
            
            end_notes = st.text_area("Catatan Penutupan", placeholder="Kondisi kas, temuan, dll...")
            
            if st.button("🔚 Tutup Shift", type="primary", use_container_width=True):
                variance = end_shift(drawer_id, actual_balance_input, denom_counts, end_notes)
                
                if variance == 0:
                    st.success("✅ Shift ditutup dengan saldo sesuai!")
                elif variance > 0:
                    st.warning(f"⚠️ Shift ditutup dengan selisih lebih Rp {variance:,.0f}")
                else:
                    st.error(f"❌ Shift ditutup dengan selisih kurang Rp {abs(variance):,.0f}")
                
                st.rerun()

def cash_reports_page():
    """Cash management reports page"""
    st.subheader("📊 Laporan Kas")
    
    # Date range filter
    col1, col2, col3 = st.columns(3)
    with col1:
        start_date = st.date_input("Dari Tanggal", value=date.today().replace(day=1))
    with col2:
        end_date = st.date_input("Sampai Tanggal", value=date.today())
    with col3:
        user_filter = st.selectbox("Filter User", ["Semua User", "User Saya"])
    
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Build query based on filters
    base_query = '''
        SELECT cd.*, u.username
        FROM cash_drawer cd
        LEFT JOIN users u ON cd.user_id = u.id
        WHERE DATE(cd.created_at) BETWEEN ? AND ?
    '''
    params = [start_date, end_date]
    
    if user_filter == "User Saya":
        base_query += " AND cd.user_id = ?"
        params.append(st.session_state.get('user_id'))
    
    base_query += " ORDER BY cd.created_at DESC"
    
    cursor.execute(base_query, params)
    shifts = cursor.fetchall()
    
    if shifts:
        # Summary metrics
        total_shifts = len(shifts)
        total_sales = sum(s[7] - s[4] for s in shifts if s[7] and s[4])  # closing - opening
        total_variance = sum(s[8] for s in shifts if s[8])
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Shift", total_shifts)
        with col2:
            st.metric("Total Penjualan", f"Rp {total_sales:,.0f}")
        with col3:
            st.metric("Total Selisih", f"Rp {total_variance:,.0f}")
        
        # Detailed shift list
        st.subheader("📋 Detail Shift")
        
        for shift in shifts:
            drawer_id, user_id, shift_start, shift_end, opening, closing, expected, actual, variance, is_active, notes, created_at, username = shift
            
            with st.container():
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    status = "🟢 Aktif" if is_active else "🔴 Selesai"
                    st.write(f"**{status}**")
                    st.caption(f"User: {username}")
                    st.caption(f"ID: {drawer_id}")
                
                with col2:
                    st.write(f"📅 {shift_start[:16]}")
                    if shift_end:
                        st.caption(f"Selesai: {shift_end[:16]}")
                
                with col3:
                    st.metric("Saldo Awal", f"Rp {opening:,.0f}")
                    if actual:
                        st.metric("Saldo Akhir", f"Rp {actual:,.0f}")
                
                with col4:
                    if variance:
                        if variance > 0:
                            st.success(f"➕ Rp {variance:,.0f}")
                        else:
                            st.error(f"➖ Rp {abs(variance):,.0f}")
                    else:
                        st.info("✅ Sesuai")
                
                if notes:
                    st.info(f"📝 {notes}")
                
                # Show cash transactions for this shift
                if st.button(f"👁️ Detail Transaksi", key=f"detail_{drawer_id}"):
                    cursor.execute('''
                        SELECT type, amount, reason, created_at
                        FROM cash_transactions
                        WHERE drawer_id = ?
                        ORDER BY created_at
                    ''', (drawer_id,))
                    
                    transactions = cursor.fetchall()
                    
                    if transactions:
                        st.write("**Transaksi Kas:**")
                        for trans in transactions:
                            trans_type, amount, reason, created_at = trans
                            icon = "➕" if trans_type == 'cash_in' else "➖"
                            st.write(f"{icon} Rp {amount:,.0f} - {reason} ({created_at[:16]})")
                
                st.divider()
    
    else:
        st.info("Tidak ada data shift untuk periode yang dipilih")
    
    conn.close()

# Initialize cash management tables when module is imported
if __name__ == "__main__":
    create_cash_management_tables()