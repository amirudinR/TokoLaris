import streamlit as st
import streamlit.components.v1 as components
import time

def create_usb_scanner_component():
    """Create USB barcode scanner component with JavaScript integration"""
    
    scanner_html = """
    <div id="scanner-container" style="margin-bottom: 20px;">
        <div style="
            background: linear-gradient(135deg, #4f46e5, #7c3aed);
            color: white;
            padding: 15px;
            border-radius: 12px;
            text-align: center;
            box-shadow: 0 4px 15px rgba(79, 70, 229, 0.3);
            margin-bottom: 10px;
        ">
            <h4 style="margin: 0; font-size: 1.1rem;">📡 USB Scanner Ready</h4>
            <p style="margin: 5px 0 0 0; font-size: 0.9rem; opacity: 0.9;">
                Scanner siap menerima input dari perangkat USB
            </p>
        </div>
        
        <input 
            type="text" 
            id="usb-scanner-input" 
            placeholder="Posisi kursor di sini untuk scan barcode..."
            style="
                width: 100%;
                padding: 12px;
                border: 2px solid #e5e7eb;
                border-radius: 8px;
                font-size: 16px;
                background: #f9fafb;
                transition: all 0.3s ease;
            "
            autocomplete="off"
            spellcheck="false"
        />
        
        <div id="scanner-status" style="
            margin-top: 10px;
            padding: 8px;
            border-radius: 6px;
            font-size: 0.9rem;
            text-align: center;
            background: #f3f4f6;
            color: #6b7280;
        ">
            ⏳ Menunggu input scanner...
        </div>
    </div>
    
    <script>
    (function() {
        const input = document.getElementById('usb-scanner-input');
        const status = document.getElementById('scanner-status');
        let scanBuffer = '';
        let scanTimeout;
        
        // Focus on input when page loads
        setTimeout(() => {
            if (input) {
                input.focus();
            }
        }, 100);
        
        // Keep focus on input
        document.addEventListener('click', function(e) {
            if (e.target !== input) {
                setTimeout(() => {
                    if (input) input.focus();
                }, 100);
            }
        });
        
        // Handle scanner input
        input.addEventListener('input', function(e) {
            const value = e.target.value;
            
            // Clear previous timeout
            if (scanTimeout) {
                clearTimeout(scanTimeout);
            }
            
            // Update status
            status.innerHTML = '🔍 Scanning: ' + value;
            status.style.background = '#dbeafe';
            status.style.color = '#1e40af';
            
            // Set timeout to process scan (scanners usually send fast input)
            scanTimeout = setTimeout(() => {
                if (value.length >= 3) {
                    // Process the barcode
                    processScan(value);
                    
                    // Clear input
                    input.value = '';
                    
                    // Update status
                    status.innerHTML = '✅ Berhasil scan: ' + value;
                    status.style.background = '#dcfce7';
                    status.style.color = '#166534';
                    
                    // Reset status after 2 seconds
                    setTimeout(() => {
                        status.innerHTML = '⏳ Menunggu input scanner...';
                        status.style.background = '#f3f4f6';
                        status.style.color = '#6b7280';
                    }, 2000);
                } else {
                    status.innerHTML = '❌ Barcode terlalu pendek';
                    status.style.background = '#fef2f2';
                    status.style.color = '#dc2626';
                }
            }, 100); // 100ms delay for scanner input completion
        });
        
        // Handle Enter key (common scanner ending)
        input.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                const value = input.value.trim();
                if (value.length >= 3) {
                    processScan(value);
                    input.value = '';
                    
                    status.innerHTML = '✅ Berhasil scan: ' + value;
                    status.style.background = '#dcfce7';
                    status.style.color = '#166534';
                    
                    setTimeout(() => {
                        status.innerHTML = '⏳ Menunggu input scanner...';
                        status.style.background = '#f3f4f6';
                        status.style.color = '#6b7280';
                    }, 2000);
                }
            }
        });
        
        // Process scanned barcode
        function processScan(barcode) {
            // Store the scanned barcode in session state
            window.parent.postMessage({
                type: 'BARCODE_SCANNED',
                barcode: barcode
            }, '*');
            
            // Trigger Streamlit rerun by setting a hidden input
            const hiddenInput = document.createElement('input');
            hiddenInput.type = 'hidden';
            hiddenInput.name = 'scanned_barcode';
            hiddenInput.value = barcode;
            hiddenInput.id = 'scanned-barcode-input';
            
            // Remove existing hidden input if any
            const existing = document.getElementById('scanned-barcode-input');
            if (existing) {
                existing.remove();
            }
            
            document.body.appendChild(hiddenInput);
            
            // Trigger change event
            const event = new Event('change', { bubbles: true });
            hiddenInput.dispatchEvent(event);
        }
        
        // Auto-focus maintenance
        setInterval(() => {
            if (document.activeElement !== input && input) {
                input.focus();
            }
        }, 1000);
        
        // Handle focus styles
        input.addEventListener('focus', function() {
            this.style.borderColor = '#4f46e5';
            this.style.background = '#ffffff';
            this.style.boxShadow = '0 0 0 3px rgba(79, 70, 229, 0.1)';
        });
        
        input.addEventListener('blur', function() {
            this.style.borderColor = '#e5e7eb';
            this.style.background = '#f9fafb';
            this.style.boxShadow = 'none';
            // Re-focus after a short delay
            setTimeout(() => {
                if (input) input.focus();
            }, 100);
        });
    })();
    </script>
    """
    
    return scanner_html

def handle_usb_scanner():
    """Handle USB scanner integration in Streamlit"""
    
    # Create the scanner component
    scanner_component = create_usb_scanner_component()
    
    # Render the component
    components.html(scanner_component, height=200)
    
    # Check for scanned barcode using query params or session state
    if 'usb_scanned_barcode' not in st.session_state:
        st.session_state.usb_scanned_barcode = None
    
    # JavaScript communication handler
    if st.session_state.get('usb_scanned_barcode'):
        barcode = st.session_state.usb_scanned_barcode
        st.session_state.usb_scanned_barcode = None  # Clear after processing
        return barcode
    
    return None

def add_usb_scanner_css():
    """Add CSS for USB scanner styling"""
    st.markdown("""
    <style>
    .usb-scanner-container {
        border: 2px dashed #4f46e5;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        background: linear-gradient(135deg, #f8faff, #f1f5ff);
        text-align: center;
    }
    
    .scanner-active {
        border-color: #10b981;
        background: linear-gradient(135deg, #f0fdf4, #dcfce7);
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.8; }
    }
    
    .scanner-input {
        width: 100%;
        padding: 12px;
        border: 2px solid #e5e7eb;
        border-radius: 8px;
        font-size: 16px;
        background: #ffffff;
        transition: all 0.3s ease;
    }
    
    .scanner-input:focus {
        outline: none;
        border-color: #4f46e5;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
    }
    
    .scanner-status {
        margin-top: 10px;
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 500;
    }
    
    .status-waiting {
        background: #f3f4f6;
        color: #6b7280;
    }
    
    .status-scanning {
        background: #dbeafe;
        color: #1e40af;
    }
    
    .status-success {
        background: #dcfce7;
        color: #166534;
    }
    
    .status-error {
        background: #fef2f2;
        color: #dc2626;
    }
    </style>
    """, unsafe_allow_html=True)

def create_scanner_settings():
    """Create scanner configuration settings"""
    st.subheader("⚙️ Pengaturan Scanner USB")
    
    with st.expander("🔧 Konfigurasi Scanner", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            auto_add = st.checkbox("Auto-add ke keranjang", value=True, 
                                 help="Otomatis tambahkan produk ke keranjang setelah scan")
            sound_enabled = st.checkbox("Bunyi notifikasi", value=True,
                                      help="Mainkan suara saat berhasil scan")
        
        with col2:
            scan_delay = st.slider("Delay scan (ms)", min_value=50, max_value=500, value=100,
                                 help="Waktu tunggu setelah input scanner")
            min_barcode_length = st.slider("Panjang barcode minimum", min_value=3, max_value=20, value=8,
                                         help="Panjang minimum barcode yang valid")
        
        st.info("💡 **Tips Penggunaan:**\n"
                "• Pastikan scanner USB sudah terhubung dan terdeteksi sistem\n"
                "• Klik pada area input scanner untuk memfokuskan\n"
                "• Scanner akan otomatis mengirim data saat barcode di-scan\n"
                "• Produk akan langsung ditambahkan ke keranjang jika ditemukan")
        
        return {
            'auto_add': auto_add,
            'sound_enabled': sound_enabled,
            'scan_delay': scan_delay,
            'min_barcode_length': min_barcode_length
        }