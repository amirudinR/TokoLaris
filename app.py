import streamlit as st
import sqlite3
from auth import login_page, logout, check_authentication
from inventory import inventory_page
from pos import pos_page
from reports import reports_page
from database import init_database
import os

# Initialize database
init_database()

# Set page config
st.set_page_config(
    page_title="Sistem Inventory & POS Oleh-oleh",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #1f77b4;
        padding: 1rem 0;
        border-bottom: 2px solid #1f77b4;
        margin-bottom: 2rem;
    }
    .sidebar-content {
        padding: 1rem;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Check if user is authenticated
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if not st.session_state.authenticated:
        login_page()
        return
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
        st.title("🏪 Toko Oleh-oleh")
        st.markdown(f"**Selamat datang, {st.session_state.username}**")
        st.markdown(f"**Role:** {st.session_state.user_role}")
        
        # Navigation based on role
        if st.session_state.user_role == 'admin':
            page_options = {
                "Dashboard": "📊",
                "Inventory": "📦", 
                "Point of Sale": "💰",
                "Laporan": "📈",
                "Pengguna": "👥"
            }
        else:  # sales role
            page_options = {
                "Point of Sale": "💰",
                "Inventory": "📦"
            }
        
        selected_page = st.selectbox(
            "Pilih Menu:",
            list(page_options.keys()),
            format_func=lambda x: f"{page_options[x]} {x}"
        )
        
        st.markdown("---")
        if st.button("🚪 Logout"):
            logout()
            st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Main content area
    st.markdown('<h1 class="main-header">Sistem Inventory & POS Toko Oleh-oleh</h1>', unsafe_allow_html=True)
    
    # Route to appropriate page
    if selected_page == "Dashboard":
        dashboard_page()
    elif selected_page == "Inventory":
        inventory_page()
    elif selected_page == "Point of Sale":
        pos_page()
    elif selected_page == "Laporan":
        reports_page()
    elif selected_page == "Pengguna":
        user_management_page()

def dashboard_page():
    """Admin dashboard with key metrics"""
    st.subheader("📊 Dashboard")
    
    # Get database connection
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # Total products
        cursor.execute("SELECT COUNT(*) FROM products")
        total_products = cursor.fetchone()[0]
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Total Produk", total_products)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        # Low stock items
        cursor.execute("SELECT COUNT(*) FROM products WHERE stock <= reorder_level")
        low_stock = cursor.fetchone()[0]
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Stok Menipis", low_stock)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        # Today's sales
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0) 
            FROM transactions 
            WHERE DATE(created_at) = DATE('now')
        """)
        today_sales = cursor.fetchone()[0] or 0
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Penjualan Hari Ini", f"Rp {today_sales:,.0f}")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        # Total transactions today
        cursor.execute("""
            SELECT COUNT(*) 
            FROM transactions 
            WHERE DATE(created_at) = DATE('now')
        """)
        today_transactions = cursor.fetchone()[0]
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Transaksi Hari Ini", today_transactions)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Recent transactions
    st.subheader("Transaksi Terbaru")
    cursor.execute("""
        SELECT t.id, t.total_amount, t.created_at, u.username
        FROM transactions t
        LEFT JOIN users u ON t.user_id = u.id
        ORDER BY t.created_at DESC
        LIMIT 10
    """)
    recent_transactions = cursor.fetchall()
    
    if recent_transactions:
        for trans in recent_transactions:
            col1, col2, col3, col4 = st.columns([1, 2, 2, 2])
            with col1:
                st.write(f"#{trans[0]}")
            with col2:
                st.write(f"Rp {trans[1]:,.0f}")
            with col3:
                st.write(trans[2])
            with col4:
                st.write(trans[3])
    else:
        st.info("Belum ada transaksi hari ini")
    
    # Low stock alert
    if low_stock > 0:
        st.warning(f"⚠️ Ada {low_stock} produk dengan stok menipis!")
        cursor.execute("""
            SELECT name, stock, reorder_level 
            FROM products 
            WHERE stock <= reorder_level
            ORDER BY stock ASC
        """)
        low_stock_items = cursor.fetchall()
        
        st.subheader("Produk Stok Menipis")
        for item in low_stock_items:
            st.write(f"• **{item[0]}** - Stok: {item[1]} (Min: {item[2]})")
    
    conn.close()

def user_management_page():
    """User management for admin"""
    st.subheader("👥 Manajemen Pengguna")
    
    # Get database connection
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Add new user section
    with st.expander("➕ Tambah Pengguna Baru"):
        with st.form("add_user_form"):
            new_username = st.text_input("Username")
            new_password = st.text_input("Password", type="password")
            new_role = st.selectbox("Role", ["sales", "admin"])
            new_fullname = st.text_input("Nama Lengkap")
            
            if st.form_submit_button("Tambah Pengguna"):
                if new_username and new_password:
                    try:
                        from auth import create_user
                        if create_user(new_username, new_password, new_role, new_fullname):
                            st.success("Pengguna berhasil ditambahkan!")
                            st.rerun()
                        else:
                            st.error("Username sudah ada!")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
                else:
                    st.error("Username dan password harus diisi!")
    
    # List existing users
    st.subheader("Daftar Pengguna")
    cursor.execute("SELECT id, username, role, fullname, created_at FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()
    
    if users:
        for user in users:
            col1, col2, col3, col4, col5 = st.columns([2, 2, 1, 2, 1])
            with col1:
                st.write(user[1])  # username
            with col2:
                st.write(user[3] or "N/A")  # fullname
            with col3:
                role_badge = "🔒 Admin" if user[2] == "admin" else "💰 Sales"
                st.write(role_badge)
            with col4:
                st.write(user[4])  # created_at
            with col5:
                if user[1] != st.session_state.username:  # Don't allow deleting own account
                    if st.button("🗑️", key=f"delete_{user[0]}"):
                        cursor.execute("DELETE FROM users WHERE id = ?", (user[0],))
                        conn.commit()
                        st.success("Pengguna berhasil dihapus!")
                        st.rerun()
    else:
        st.info("Belum ada pengguna lain")
    
    conn.close()

if __name__ == "__main__":
    main()
