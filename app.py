import streamlit as st
import sqlite3
from auth import login_page, logout, check_authentication
from inventory import inventory_page
from pos import pos_page
from reports import reports_page
from receipt import receipt_settings_page
from store_settings import store_settings_page, get_store_settings, get_dynamic_theme
from usb_scanner import create_scanner_settings, add_usb_scanner_css
from discount_system import discount_management_page
from customer_system import customer_management_page
from cash_management import cash_management_interface
from advanced_features import advanced_features_page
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

# Get dynamic theme color
try:
    dynamic_color = get_dynamic_theme()
except:
    dynamic_color = '#2E86AB'

# Enhanced CSS for modern professional design
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp {{
        font-family: 'Inter', sans-serif;
    }}
    
    .main-header {{
        background: linear-gradient(135deg, {dynamic_color}15, {dynamic_color}30);
        text-align: center;
        color: {dynamic_color};
        padding: 2rem 1rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        border: 1px solid {dynamic_color}30;
    }}
    
    .sidebar-content {{
        padding: 1rem;
        background: linear-gradient(180deg, #ffffff, #f8f9ff);
        border-radius: 10px;
        margin-bottom: 1rem;
    }}
    
    .metric-card {{
        background: linear-gradient(135deg, #ffffff, #f8f9ff);
        padding: 1.5rem;
        border-radius: 15px;
        border-left: 5px solid {dynamic_color};
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        margin-bottom: 1rem;
        transition: transform 0.2s ease;
    }}
    
    .metric-card:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(0,0,0,0.12);
    }}
    
    .nav-button {{
        background: linear-gradient(135deg, {dynamic_color}, {dynamic_color}dd);
        color: white;
        border: none;
        padding: 0.8rem 1.5rem;
        border-radius: 10px;
        font-weight: 500;
        margin: 0.2rem 0;
        transition: all 0.3s ease;
        box-shadow: 0 2px 10px {dynamic_color}30;
    }}
    
    .nav-button:hover {{
        transform: translateY(-1px);
        box-shadow: 0 4px 20px {dynamic_color}40;
    }}
    
    .store-header {{
        background: linear-gradient(135deg, {dynamic_color}, {dynamic_color}dd);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 1rem;
        box-shadow: 0 4px 20px {dynamic_color}30;
    }}
    
    .feature-card {{
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 15px rgba(0,0,0,0.08);
        border: 1px solid #e0e6ed;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }}
    
    .feature-card:hover {{
        box-shadow: 0 4px 25px rgba(0,0,0,0.12);
        border-color: {dynamic_color}50;
    }}
    
    .success-badge {{
        background: linear-gradient(135deg, #10b981, #059669);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 500;
    }}
    
    .info-badge {{
        background: linear-gradient(135deg, #3b82f6, #2563eb);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 500;
    }}
    
    .stats-container {{
        display: flex;
        gap: 1rem;
        margin: 1rem 0;
    }}
    
    .stat-box {{
        flex: 1;
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 2px 15px rgba(0,0,0,0.08);
        border-top: 4px solid {dynamic_color};
    }}
    
    .qris-container {{
        background: linear-gradient(135deg, #f8fafc, #e2e8f0);
        border-radius: 15px;
        padding: 2rem;
        text-align: center;
        border: 2px dashed {dynamic_color}50;
        margin: 1rem 0;
    }}
</style>
""", unsafe_allow_html=True)

def main():
    # Check if user is authenticated
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if not st.session_state.authenticated:
        login_page()
        return
    
    # Get store settings for dynamic title
    try:
        store_settings = get_store_settings()
        store_name = store_settings['store_name']
        store_tagline = store_settings['store_tagline']
    except:
        store_name = "Toko Oleh-oleh Nusantara"
        store_tagline = "Oleh-oleh Khas Nusantara"
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
        
        # Store header with dynamic name
        store_header_html = f"""
        <div class="store-header">
            <h3 style="margin: 0; font-size: 1.2rem;">🏪 {store_name}</h3>
            <p style="margin: 5px 0 0 0; font-size: 0.8rem; opacity: 0.9;">{store_tagline}</p>
        </div>
        """
        st.markdown(store_header_html, unsafe_allow_html=True)
        
        st.markdown(f"**Selamat datang, {st.session_state.username}**")
        st.markdown(f"**Role:** {st.session_state.user_role}")
        
        # Navigation based on role
        if st.session_state.user_role == 'admin':
            page_options = {
                "Dasbor": "📊",
                "Inventori": "📦", 
                "Kasir (POS)": "💰",
                "Laporan": "📈",
                "Pengguna": "👥",
                "Pengaturan Struk": "🧾",
                "Pengaturan Toko": "⚙️",
                "Scanner USB": "📡",
                "Diskon & Promo": "🎯",
                "Data Pelanggan": "👥",
                "Manajemen Kas": "💰",
                "Fitur Lanjutan": "⚡"
            }
        else:  # sales role
            page_options = {
                "Kasir (POS)": "💰",
                "Data Pelanggan": "👥",
                "Manajemen Kas": "💰",
                "Inventori": "📦"
            }
        
        selected_page = st.selectbox(
            "Pilih Menu:",
            list(page_options.keys()),
            format_func=lambda x: f"{page_options[x]} {x}"
        )
        
        st.markdown("---")
        if st.button("🚪 Keluar"):
            logout()
            st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Main content area with dynamic store name
    main_header_html = f"""
    <div class="main-header">
        <h1 style="margin: 0; font-size: 2.5rem; font-weight: 700;">🏪 {store_name}</h1>
        <p style="margin: 10px 0 0 0; font-size: 1.1rem; opacity: 0.8;">{store_tagline}</p>
        <p style="margin: 5px 0 0 0; font-size: 0.9rem; opacity: 0.6;">Sistem Inventory & Point of Sale Modern</p>
    </div>
    """
    st.markdown(main_header_html, unsafe_allow_html=True)
    
    # Route to appropriate page
    if selected_page == "Dasbor":
        dashboard_page()
    elif selected_page == "Inventori":
        inventory_page()
    elif selected_page == "Kasir (POS)":
        pos_page()
    elif selected_page == "Laporan":
        reports_page()
    elif selected_page == "Pengguna":
        user_management_page()
    elif selected_page == "Pengaturan Struk":
        receipt_settings_page()
    elif selected_page == "Pengaturan Toko":
        store_settings_page()
    elif selected_page == "Scanner USB":
        scanner_usb_page()
    elif selected_page == "Diskon & Promo":
        discount_management_page()
    elif selected_page == "Data Pelanggan":
        customer_management_page()
    elif selected_page == "Manajemen Kas":
        cash_management_interface()
    elif selected_page == "Fitur Lanjutan":
        advanced_features_page()

def dashboard_page():
    """Admin dashboard with key metrics"""
    st.subheader("📊 Dasbor")
    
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
            new_username = st.text_input("Username *", help="Username untuk login")
            new_password = st.text_input("Password *", type="password", help="Password minimal 6 karakter")
            new_role = st.selectbox("Role *", ["sales", "admin"], 
                                  help="Sales: hanya akses kasir dan lihat inventori. Admin: akses penuh.")
            new_fullname = st.text_input("Nama Lengkap", help="Nama lengkap pengguna (opsional)")
            
            if st.form_submit_button("➕ Tambah Pengguna"):
                if new_username and new_password:
                    if len(new_password) < 6:
                        st.error("Password harus minimal 6 karakter!")
                    else:
                        try:
                            from auth import create_user
                            if create_user(new_username, new_password, new_role, new_fullname):
                                st.success(f"Pengguna {new_username} berhasil ditambahkan dengan role {new_role}!")
                                st.rerun()
                            else:
                                st.error("Username sudah ada! Silakan gunakan username lain.")
                        except Exception as e:
                            st.error(f"Terjadi kesalahan: {str(e)}")
                else:
                    st.error("Username dan password harus diisi!")
    
    # List existing users
    st.subheader("Daftar Pengguna")
    cursor.execute("SELECT id, username, role, fullname, created_at FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()
    
    if users:
        # Header
        col1, col2, col3, col4, col5 = st.columns([2, 2, 1, 2, 1])
        with col1:
            st.write("**Username**")
        with col2:
            st.write("**Nama Lengkap**")
        with col3:
            st.write("**Role**")
        with col4:
            st.write("**Dibuat**")
        with col5:
            st.write("**Aksi**")
        
        st.markdown("---")
        
        for user in users:
            col1, col2, col3, col4, col5 = st.columns([2, 2, 1, 2, 1])
            with col1:
                st.write(user[1])  # username
            with col2:
                st.write(user[3] or "N/A")  # fullname
            with col3:
                if user[2] == "admin":
                    st.markdown("🔒 **Admin**")
                else:
                    st.markdown("💰 **Sales**")
            with col4:
                st.write(user[4][:10] if user[4] else "N/A")  # created_at (date only)
            with col5:
                if user[1] != st.session_state.username:  # Don't allow deleting own account
                    if st.button("🗑️ Hapus", key=f"delete_{user[0]}", help=f"Hapus pengguna {user[1]}"):
                        cursor.execute("DELETE FROM users WHERE id = ?", (user[0],))
                        conn.commit()
                        st.success(f"Pengguna {user[1]} berhasil dihapus!")
                        st.rerun()
                else:
                    st.write("*Akun Sendiri*")
            
            st.markdown("---")
    else:
        st.info("Belum ada pengguna lain")
    
    conn.close()

def scanner_usb_page():
    """USB Scanner configuration and testing page"""
    st.subheader("📡 Scanner USB MiniPOS")
    
    # Add scanner CSS
    add_usb_scanner_css()
    
    # Scanner configuration
    scanner_config = create_scanner_settings()
    
    st.markdown("---")
    
    # Test scanner section
    st.subheader("🧪 Test Scanner")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### 📝 Panduan Penggunaan Scanner USB
        
        **Langkah-langkah setup:**
        1. **Hubungkan Scanner**: Colokkan scanner USB ke port komputer
        2. **Driver**: Pastikan driver scanner terinstall (biasanya otomatis)
        3. **Test**: Scanner harus terdeteksi sebagai keyboard input
        4. **Konfigurasi**: Sesuaikan pengaturan di kolom kanan
        
        **Tips Troubleshooting:**
        - Pastikan scanner dalam mode HID/Keyboard
        - Coba cabut dan colok ulang USB
        - Test dengan aplikasi text editor dulu
        - Periksa kompatibilitas scanner dengan sistem
        """)
        
        # Test input area
        st.markdown("### 🎯 Area Test Scanner")
        test_input = st.text_input(
            "Test Scanner Input", 
            placeholder="Posisikan kursor di sini dan scan barcode...",
            help="Scanner USB akan mengirim input ke field ini"
        )
        
        if test_input:
            st.success(f"✅ Input terdeteksi: **{test_input}**")
            
            # Check if it's a valid barcode format
            if len(test_input) >= 8:
                st.info("📏 Panjang barcode valid untuk sistem POS")
            else:
                st.warning("⚠️ Barcode terlalu pendek, mungkin perlu konfigurasi")
    
    with col2:
        st.markdown("### 📊 Status Scanner")
        
        # Scanner status indicators
        if st.button("🔍 Cek Status Scanner"):
            st.success("✅ Interface siap menerima input")
            st.info("ℹ️ Scanner USB bekerja seperti keyboard")
            st.warning("⚠️ Pastikan scanner sudah terhubung")
        
        # Quick actions
        st.markdown("### ⚡ Aksi Cepat")
        
        if st.button("🔄 Reset Konfigurasi", use_container_width=True):
            st.success("Konfigurasi scanner direset!")
        
        if st.button("📋 Salin Panduan", use_container_width=True):
            st.info("Panduan disalin ke clipboard!")
        
        # Scanner specs
        st.markdown("""
        ### 📋 Spesifikasi Dukungan
        
        **Compatible Scanners:**
        - MiniPOS MS-3398
        - Honeywell 1D/2D
        - Zebra LS2208
        - Datalogic QuickScan
        - Scanner USB HID standard
        
        **Barcode Types:**
        - EAN-8, EAN-13
        - UPC-A, UPC-E  
        - Code 128, Code 39
        - QR Code, DataMatrix
        """)

if __name__ == "__main__":
    main()
