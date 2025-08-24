import streamlit as st
import sqlite3
from datetime import datetime
import qrcode
import io
import base64

def get_store_settings():
    """Get current store settings"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM store_settings WHERE id = 1")
    settings = cursor.fetchone()
    conn.close()
    
    if settings:
        return {
            'store_name': settings[1],
            'store_tagline': settings[2],
            'qris_enabled': bool(settings[3]),
            'qris_merchant_id': settings[4],
            'auto_print_enabled': bool(settings[5]),
            'theme_color': settings[6],
            'logo_url': settings[7]
        }
    else:
        return {
            'store_name': 'Toko Oleh-oleh Nusantara',
            'store_tagline': 'Oleh-oleh Khas Nusantara',
            'qris_enabled': False,
            'qris_merchant_id': '',
            'auto_print_enabled': False,
            'theme_color': '#2E86AB',
            'logo_url': ''
        }

def update_store_settings(store_name, store_tagline, qris_enabled, qris_merchant_id, auto_print_enabled, theme_color, logo_url):
    """Update store settings"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE store_settings 
        SET store_name = ?, store_tagline = ?, qris_enabled = ?, qris_merchant_id = ?, 
            auto_print_enabled = ?, theme_color = ?, logo_url = ?, updated_at = ?
        WHERE id = 1
    ''', (store_name, store_tagline, qris_enabled, qris_merchant_id, auto_print_enabled, theme_color, logo_url, datetime.now()))
    
    conn.commit()
    conn.close()

def generate_qris_code(amount, merchant_id):
    """Generate QRIS code for payment"""
    # Format QRIS string (simplified version)
    qris_string = f"00020101021226{len(merchant_id):02d}{merchant_id}5204000053033605404{amount:04.0f}5802ID5925{merchant_id[:25]}6007Jakarta"
    
    # Generate QR code
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qris_string)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64 for display
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return img_str

def store_settings_page():
    """Store settings configuration page"""
    st.subheader("⚙️ Pengaturan Toko")
    
    # Get current settings
    settings = get_store_settings()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Basic Store Information
        with st.expander("🏪 Informasi Dasar Toko", expanded=True):
            with st.form("store_basic_settings"):
                store_name = st.text_input("Nama Toko", value=settings['store_name'])
                store_tagline = st.text_input("Tagline/Slogan", value=settings['store_tagline'])
                theme_color = st.color_picker("Warna Tema", value=settings['theme_color'])
                logo_url = st.text_input("URL Logo (opsional)", value=settings['logo_url'])
                
                if st.form_submit_button("💾 Simpan Informasi Dasar"):
                    update_store_settings(
                        store_name, store_tagline, 
                        settings['qris_enabled'], settings['qris_merchant_id'],
                        settings['auto_print_enabled'], theme_color, logo_url
                    )
                    st.success("Informasi dasar toko berhasil disimpan!")
                    st.rerun()
        
        # QRIS Settings
        with st.expander("💳 Pengaturan QRIS"):
            with st.form("qris_settings"):
                qris_enabled = st.checkbox("Aktifkan Pembayaran QRIS", value=settings['qris_enabled'])
                qris_merchant_id = st.text_input("Merchant ID QRIS", value=settings['qris_merchant_id'], 
                                               help="ID merchant yang diperoleh dari bank atau payment gateway")
                auto_print_enabled = st.checkbox("Auto Print Barcode Setelah Pembayaran", value=settings['auto_print_enabled'])
                
                if st.form_submit_button("💾 Simpan Pengaturan QRIS"):
                    update_store_settings(
                        settings['store_name'], settings['store_tagline'],
                        qris_enabled, qris_merchant_id, auto_print_enabled,
                        settings['theme_color'], settings['logo_url']
                    )
                    st.success("Pengaturan QRIS berhasil disimpan!")
                    st.rerun()
        
        # Preview QRIS
        if settings['qris_enabled'] and settings['qris_merchant_id']:
            with st.expander("🔍 Preview QRIS"):
                test_amount = st.number_input("Jumlah untuk Test QRIS", min_value=1000, value=10000, step=1000)
                
                if st.button("Generate QRIS Preview"):
                    try:
                        qris_img = generate_qris_code(test_amount, settings['qris_merchant_id'])
                        st.image(f"data:image/png;base64,{qris_img}", caption=f"QRIS untuk pembayaran Rp {test_amount:,.0f}")
                    except Exception as e:
                        st.error(f"Error generating QRIS: {str(e)}")
    
    with col2:
        # Store Preview
        st.markdown("### 🔍 Preview Tampilan")
        
        # Preview card with current settings
        preview_html = f"""
        <div style="
            background: linear-gradient(135deg, {settings['theme_color']}15, {settings['theme_color']}30);
            border: 2px solid {settings['theme_color']};
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            margin: 10px 0;
        ">
            <h2 style="color: {settings['theme_color']}; margin: 0;">
                🏪 {settings['store_name']}
            </h2>
            <p style="color: #666; font-style: italic; margin: 5px 0;">
                {settings['store_tagline']}
            </p>
            <div style="
                background: white;
                border-radius: 10px;
                padding: 10px;
                margin-top: 10px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            ">
                <small style="color: #888;">Sistem POS Modern</small>
            </div>
        </div>
        """
        st.markdown(preview_html, unsafe_allow_html=True)
        
        # Status indicators
        st.markdown("### 📊 Status Fitur")
        
        if settings['qris_enabled']:
            st.success("✅ QRIS Aktif")
        else:
            st.info("⏸️ QRIS Nonaktif")
            
        if settings['auto_print_enabled']:
            st.success("✅ Auto Print Aktif")
        else:
            st.info("⏸️ Auto Print Nonaktif")
        
        # Quick actions
        st.markdown("### ⚡ Aksi Cepat")
        
        if st.button("🔄 Reset ke Default", use_container_width=True):
            update_store_settings(
                'Toko Oleh-oleh Nusantara',
                'Oleh-oleh Khas Nusantara Terpercaya',
                False, '', False, '#2E86AB', ''
            )
            st.success("Pengaturan direset ke default!")
            st.rerun()

def get_dynamic_theme():
    """Get dynamic theme based on store settings"""
    settings = get_store_settings()
    return settings['theme_color']