import streamlit as st
import sqlite3
import hashlib

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed_password):
    """Verify password against hash"""
    return hash_password(password) == hashed_password

def authenticate_user(username, password):
    """Authenticate user and return user info"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, username, password_hash, role, fullname
        FROM users
        WHERE username = ?
    ''', (username,))
    
    user = cursor.fetchone()
    conn.close()
    
    if user and verify_password(password, user[2]):
        return {
            'id': user[0],
            'username': user[1],
            'role': user[3],
            'fullname': user[4]
        }
    return None

def create_user(username, password, role='sales', fullname=None):
    """Create new user"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Check if username already exists
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
    if cursor.fetchone()[0] > 0:
        conn.close()
        return False
    
    # Create new user
    password_hash = hash_password(password)
    cursor.execute('''
        INSERT INTO users (username, password_hash, role, fullname)
        VALUES (?, ?, ?, ?)
    ''', (username, password_hash, role, fullname))
    
    conn.commit()
    conn.close()
    return True

def login_page():
    """Display login page"""
    st.markdown("""
    <div style='text-align: center; padding: 2rem;'>
        <h1>🏪 Sistem Inventory & POS</h1>
        <h3>Toko Oleh-oleh Nusantara</h3>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.subheader("🔐 Login")
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Masukkan username")
            password = st.text_input("Password", type="password", placeholder="Masukkan password")
            
            login_button = st.form_submit_button("Login", use_container_width=True)
            
            if login_button:
                if username and password:
                    user = authenticate_user(username, password)
                    if user:
                        st.session_state.authenticated = True
                        st.session_state.user_id = user['id']
                        st.session_state.username = user['username']
                        st.session_state.user_role = user['role']
                        st.session_state.fullname = user['fullname']
                        st.success("Login berhasil!")
                        st.rerun()
                    else:
                        st.error("Username atau password salah!")
                else:
                    st.error("Username dan password harus diisi!")
        
        st.info("**Default Login:**\n\nAdmin: admin / admin123")

def check_authentication():
    """Check if user is authenticated"""
    return st.session_state.get('authenticated', False)

def logout():
    """Logout user"""
    keys_to_clear = ['authenticated', 'user_id', 'username', 'user_role', 'fullname']
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]
    
    # Clear cart if exists
    if 'cart' in st.session_state:
        del st.session_state['cart']

def require_admin():
    """Check if current user is admin"""
    if not check_authentication() or st.session_state.get('user_role') != 'admin':
        st.error("Akses ditolak! Hanya admin yang dapat mengakses halaman ini.")
        st.stop()
