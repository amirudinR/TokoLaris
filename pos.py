import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
from receipt import generate_receipt
from store_settings import get_store_settings, generate_qris_code
from usb_scanner import handle_usb_scanner, add_usb_scanner_css, create_scanner_settings
from discount_system import discount_interface, create_discount_tables
from customer_system import customer_interface, create_customer_tables, update_customer_stats
import io
import base64
import qrcode

def pos_page():
    """Point of Sale interface"""
    st.subheader("💰 Kasir (Point of Sale)")
    
    # Add USB scanner CSS
    add_usb_scanner_css()
    
    # Initialize cart in session state
    if 'cart' not in st.session_state:
        st.session_state.cart = []
    
    # Create tables for new features
    create_discount_tables()
    create_customer_tables()
    
    # USB Scanner Section
    with st.expander("📡 Scanner USB MiniPOS", expanded=True):
        col_scanner1, col_scanner2 = st.columns([2, 1])
        
        with col_scanner1:
            # Handle USB scanner
            scanned_barcode = handle_usb_scanner()
            
            if scanned_barcode:
                st.success(f"✅ Barcode ter-scan: {scanned_barcode}")
                add_product_by_barcode(scanned_barcode)
                st.rerun()
        
        with col_scanner2:
            # Scanner settings - simplified for space
            st.markdown("**⚙️ Pengaturan Cepat**")
            auto_add = st.checkbox("Auto-add produk", value=True, key="scanner_auto_add")
            if st.button("🔄 Reset Scanner", key="reset_scanner"):
                if 'usb_scanned_barcode' in st.session_state:
                    del st.session_state['usb_scanned_barcode']
                st.success("Scanner direset!")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        product_selection()
    
    with col2:
        # Customer selection
        selected_customer = customer_interface()
        
        st.divider()
        
        # Shopping cart
        shopping_cart(selected_customer)

def product_selection():
    """Product selection interface"""
    st.subheader("Pilih Produk")
    
    # Search products
    search_col1, search_col2 = st.columns([2, 1])
    
    with search_col1:
        search_term = st.text_input("🔍 Cari produk", placeholder="Nama atau barcode produk")
    
    with search_col2:
        category_filter = st.selectbox("Kategori", ["Semua"] + get_categories())
    
    # Manual barcode entry and quick add section
    with st.expander("📱 Scan Barcode / Tambah Cepat"):
        col1, col2 = st.columns([3, 1])
        with col1:
            barcode_input = st.text_input("Scan/Input Barcode", placeholder="Scan atau ketik barcode produk", label_visibility="collapsed")
        with col2:
            if st.button("➕ Tambah", key="add_by_barcode", use_container_width=True):
                if barcode_input:
                    add_product_by_barcode(barcode_input.strip())
                    st.rerun()
                else:
                    st.error("Masukkan barcode terlebih dahulu!")
    
    # Auto-add when Enter is pressed (only for new barcodes)
    if barcode_input and barcode_input.strip():
        current_barcode = barcode_input.strip()
        # Check if this is a new barcode input and has valid length
        if (len(current_barcode) >= 3 and 
            ('last_barcode' not in st.session_state or st.session_state.last_barcode != current_barcode)):
            st.session_state.last_barcode = current_barcode
            add_product_by_barcode(current_barcode)
            st.rerun()
    
    # Get products from database
    conn = sqlite3.connect('inventory_pos.db')
    
    query = "SELECT * FROM products WHERE stock > 0"
    params = []
    
    if search_term:
        query += " AND (name LIKE ? OR barcode LIKE ?)"
        params.extend([f"%{search_term}%", f"%{search_term}%"])
    
    if category_filter != "Semua":
        query += " AND category = ?"
        params.append(category_filter)
    
    query += " ORDER BY name LIMIT 20"
    
    products = pd.read_sql_query(query, conn, params=params)
    conn.close()
    
    if not products.empty:
        # Display products in grid
        cols_per_row = 2
        for i in range(0, len(products), cols_per_row):
            cols = st.columns(cols_per_row)
            
            for j, col in enumerate(cols):
                if i + j < len(products):
                    product = products.iloc[i + j]
                    
                    with col:
                        with st.container():
                            st.write(f"**{product['name']}**")
                            st.write(f"Kategori: {product['category']}")
                            st.write(f"Harga: Rp {product['sell_price']:,.0f}")
                            st.write(f"Stok: {product['stock']}")
                            
                            if st.button(f"➕ Tambah", key=f"add_{product['id']}"):
                                add_to_cart(product)
                                st.rerun()
                        
                        st.markdown("---")
    else:
        st.info("Tidak ada produk ditemukan atau semua produk habis")

def add_product_by_barcode(barcode):
    """Add product to cart by barcode"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM products WHERE barcode = ? AND stock > 0", (barcode,))
    product = cursor.fetchone()
    conn.close()
    
    if product:
        # Convert to dict
        product_dict = {
            'id': product[0],
            'name': product[1],
            'category': product[2],
            'barcode': product[3],
            'buy_price': product[4],
            'sell_price': product[5],
            'stock': product[6],
            'reorder_level': product[7],
            'description': product[8]
        }
        add_to_cart(product_dict)
        st.success(f"Produk {product_dict['name']} ditambahkan ke keranjang")
    else:
        st.error("Produk tidak ditemukan atau stok habis")

def add_to_cart(product):
    """Add product to shopping cart"""
    # Check if product already in cart
    for item in st.session_state.cart:
        if item['id'] == product['id']:
            if item['quantity'] < product['stock']:
                item['quantity'] += 1
                item['total'] = item['quantity'] * item['price']
                return
            else:
                st.error("Stok tidak mencukupi")
                return
    
    # Add new item to cart
    cart_item = {
        'id': product['id'],
        'name': product['name'],
        'price': product['sell_price'],
        'quantity': 1,
        'total': product['sell_price'],
        'stock': product['stock']
    }
    st.session_state.cart.append(cart_item)

def shopping_cart(selected_customer=None):
    """Shopping cart interface"""
    st.subheader("🛒 Keranjang Belanja")
    
    if not st.session_state.cart:
        st.info("Keranjang kosong")
        return
    
    total_amount = 0
    
    # Display cart items
    for i, item in enumerate(st.session_state.cart):
        with st.container():
            st.write(f"**{item['name']}**")
            
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                # Quantity input
                new_qty = st.number_input(
                    "Jumlah", 
                    min_value=1, 
                    max_value=item['stock'],
                    value=item['quantity'], 
                    key=f"qty_{item['id']}_{i}"
                )
                
                if new_qty != item['quantity']:
                    st.session_state.cart[i]['quantity'] = new_qty
                    st.session_state.cart[i]['total'] = new_qty * item['price']
                    st.rerun()
            
            with col2:
                st.write(f"Rp {item['price']:,.0f}")
                st.write(f"Total: Rp {item['total']:,.0f}")
            
            with col3:
                if st.button("🗑️", key=f"remove_{item['id']}_{i}"):
                    st.session_state.cart.pop(i)
                    st.rerun()
        
        total_amount += item['total']
        st.markdown("---")
    
    # Cart summary
    st.subheader("Ringkasan")
    st.write(f"**Total Item:** {sum(item['quantity'] for item in st.session_state.cart)}")
    st.write(f"**Subtotal:** Rp {total_amount:,.0f}")
    
    # Discount interface
    discount_amount, applied_discount = discount_interface(total_amount)
    
    # Calculate final total
    final_total = total_amount - discount_amount
    if discount_amount > 0:
        st.success(f"🎯 **Total Setelah Diskon: Rp {final_total:,.0f}**")
    else:
        final_total = total_amount
        st.info(f"💰 **Total Bayar: Rp {final_total:,.0f}**")
    
    # Get store settings for QRIS
    try:
        store_settings = get_store_settings()
        qris_enabled = store_settings['qris_enabled']
        qris_merchant_id = store_settings['qris_merchant_id']
    except:
        qris_enabled = False
        qris_merchant_id = ""
    
    # Payment method options
    payment_options = ["Tunai", "Transfer Bank", "E-wallet", "Kartu Kredit"]
    if qris_enabled and qris_merchant_id:
        payment_options.insert(1, "QRIS")
    
    payment_method = st.selectbox("Metode Pembayaran", payment_options)
    
    # Show QRIS code if selected
    if payment_method == "QRIS" and qris_enabled:
        with st.expander("📱 QR Code QRIS", expanded=True):
            try:
                qris_img = generate_qris_code(final_total, qris_merchant_id)
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    st.image(f"data:image/png;base64,{qris_img}", 
                            caption=f"Scan untuk pembayaran Rp {final_total:,.0f}")
                
                st.info("💡 Instruksi: Pelanggan scan QR code di atas dengan aplikasi e-wallet/mobile banking")
                
                # Payment confirmation
                if st.checkbox("✅ Pembayaran QRIS Berhasil", key="qris_confirmed"):
                    st.success("Pembayaran QRIS dikonfirmasi! Silakan proses checkout.")
            except Exception as e:
                st.error(f"Error membuat QRIS: {str(e)}")
    
    # Checkout buttons
    col1, col2 = st.columns(2)
    
    with col1:
        # Disable checkout for QRIS until confirmed
        checkout_disabled = (payment_method == "QRIS" and not st.session_state.get('qris_confirmed', False))
        
        if st.button("💳 Bayar", use_container_width=True, type="primary", disabled=checkout_disabled):
            process_checkout(final_total, payment_method, selected_customer, applied_discount)
    
    with col2:
        if st.button("🗑️ Kosongkan Keranjang", use_container_width=True):
            st.session_state.cart = []
            if 'qris_confirmed' in st.session_state:
                del st.session_state['qris_confirmed']
            st.rerun()

def process_checkout(total_amount, payment_method, customer=None, discount=None):
    """Process the checkout transaction"""
    if not st.session_state.cart:
        st.error("Keranjang kosong!")
        return
    
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    try:
        # Start transaction
        cursor.execute("BEGIN TRANSACTION")
        
        # Insert transaction
        customer_id = customer[0] if customer else None
        cursor.execute('''
            INSERT INTO transactions (user_id, customer_id, total_amount, payment_method)
            VALUES (?, ?, ?, ?)
        ''', (st.session_state.user_id, customer_id, total_amount, payment_method))
        
        transaction_id = cursor.lastrowid
        
        # Record discount if applied
        if discount:
            cursor.execute('''
                INSERT INTO transaction_discounts (transaction_id, discount_type_id, discount_amount)
                VALUES (?, ?, ?)
            ''', (transaction_id, discount['type'][0], discount['amount']))
        
        # Update customer stats if customer selected
        if customer:
            update_customer_stats(customer_id, total_amount)
        
        # Insert transaction items and update stock
        for item in st.session_state.cart:
            # Insert transaction item
            cursor.execute('''
                INSERT INTO transaction_items (transaction_id, product_id, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?)
            ''', (transaction_id, item['id'], item['quantity'], item['price'], item['total']))
            
            # Update product stock
            cursor.execute('''
                UPDATE products SET stock = stock - ? WHERE id = ?
            ''', (item['quantity'], item['id']))
        
        # Commit transaction
        conn.commit()
        
        st.success("✅ Transaksi berhasil!")
        
        # Generate receipt
        receipt_data = {
            'transaction_id': transaction_id,
            'items': st.session_state.cart.copy(),
            'total_amount': total_amount,
            'payment_method': payment_method,
            'cashier': st.session_state.username,
            'timestamp': datetime.now()
        }
        
        # Show receipt option and auto print  
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🖨️ Cetak Struk", use_container_width=True):
                pdf_data = generate_receipt(receipt_data)
                st.download_button(
                    label="📄 Download Struk (PDF)",
                    data=pdf_data,
                    file_name=f"struk_{transaction_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        
        with col2:
            # Auto print barcode if enabled
            try:
                store_settings = get_store_settings()
                auto_print_enabled = store_settings['auto_print_enabled']
                
                if auto_print_enabled and st.button("🏷️ Print Barcode", use_container_width=True):
                    # Generate barcode for transaction
                    barcode_data = generate_transaction_barcode(transaction_id)
                    st.download_button(
                        label="📄 Download Barcode",
                        data=barcode_data,
                        file_name=f"barcode_{transaction_id}.png",
                        mime="image/png",
                        use_container_width=True
                    )
            except:
                pass
                
        with col3:
            if st.button("🔄 Transaksi Baru", use_container_width=True):
                # Clear the receipt data and cart for new transaction
                if 'cart' in st.session_state:
                    del st.session_state['cart']
                if 'qris_confirmed' in st.session_state:
                    del st.session_state['qris_confirmed']
                st.rerun()
        
        # Clear cart
        st.session_state.cart = []
        
    except Exception as e:
        cursor.execute("ROLLBACK")
        st.error(f"Terjadi kesalahan saat memproses transaksi: {str(e)}")
    finally:
        conn.close()

def get_categories():
    """Get list of product categories"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND stock > 0")
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return categories

def generate_transaction_barcode(transaction_id):
    """Generate barcode for transaction"""
    # Create barcode for transaction ID
    barcode_text = f"TXN{transaction_id:06d}"
    
    # Generate QR code
    qr = qrcode.QRCode(version=1, box_size=8, border=4)
    qr.add_data(barcode_text)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to bytes
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return buffer.getvalue()
