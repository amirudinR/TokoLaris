import sqlite3
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import io
from datetime import datetime

def get_receipt_settings():
    """Get receipt settings from database"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM receipt_settings WHERE id = 1")
    settings = cursor.fetchone()
    conn.close()
    
    if settings:
        return {
            'store_name': settings[1],
            'store_address': settings[2],
            'store_phone': settings[3],
            'footer_message': settings[4]
        }
    else:
        return {
            'store_name': 'Toko Oleh-oleh Nusantara',
            'store_address': 'Jl. Contoh No. 123, Jakarta',
            'store_phone': '021-1234567',
            'footer_message': 'Terima kasih atas kunjungan Anda!'
        }

def update_receipt_settings(store_name, store_address, store_phone, footer_message):
    """Update receipt settings"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO receipt_settings (id, store_name, store_address, store_phone, footer_message)
        VALUES (1, ?, ?, ?, ?)
    ''', (store_name, store_address, store_phone, footer_message))
    
    conn.commit()
    conn.close()

def generate_receipt(receipt_data):
    """Generate PDF receipt"""
    buffer = io.BytesIO()
    
    # Create PDF document
    doc = SimpleDocTemplate(
        buffer,
        pagesize=(4*inch, 11*inch),  # Receipt paper size
        rightMargin=0.2*inch,
        leftMargin=0.2*inch,
        topMargin=0.3*inch,
        bottomMargin=0.3*inch
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=14,
        alignment=TA_CENTER,
        spaceAfter=6
    )
    
    center_style = ParagraphStyle(
        'CustomCenter',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_CENTER,
        spaceAfter=6
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=9,
        spaceAfter=3
    )
    
    # Get receipt settings
    settings = get_receipt_settings()
    
    # Build content
    content = []
    
    # Store header
    content.append(Paragraph(settings['store_name'], title_style))
    if settings['store_address']:
        content.append(Paragraph(settings['store_address'], center_style))
    if settings['store_phone']:
        content.append(Paragraph(f"Telp: {settings['store_phone']}", center_style))
    
    content.append(Spacer(1, 0.1*inch))
    content.append(Paragraph("=" * 40, center_style))
    content.append(Spacer(1, 0.1*inch))
    
    # Transaction info
    content.append(Paragraph(f"No. Transaksi: {receipt_data['transaction_id']}", normal_style))
    content.append(Paragraph(f"Tanggal: {receipt_data['timestamp'].strftime('%d/%m/%Y %H:%M:%S')}", normal_style))
    content.append(Paragraph(f"Kasir: {receipt_data['cashier']}", normal_style))
    content.append(Paragraph(f"Pembayaran: {receipt_data['payment_method']}", normal_style))
    
    content.append(Spacer(1, 0.1*inch))
    content.append(Paragraph("-" * 40, center_style))
    content.append(Spacer(1, 0.1*inch))
    
    # Items table
    table_data = [['Item', 'Qty', 'Harga', 'Total']]
    
    for item in receipt_data['items']:
        table_data.append([
            item['name'][:20],  # Limit name length
            str(item['quantity']),
            f"{item['price']:,.0f}",
            f"{item['total']:,.0f}"
        ])
    
    # Create table
    table = Table(table_data, colWidths=[1.8*inch, 0.4*inch, 0.7*inch, 0.7*inch])
    table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    content.append(table)
    content.append(Spacer(1, 0.1*inch))
    
    # Total
    content.append(Paragraph("-" * 40, center_style))
    content.append(Paragraph(f"<b>TOTAL: Rp {receipt_data['total_amount']:,.0f}</b>", center_style))
    content.append(Paragraph("=" * 40, center_style))
    
    content.append(Spacer(1, 0.2*inch))
    
    # Footer message
    if settings['footer_message']:
        content.append(Paragraph(settings['footer_message'], center_style))
    
    content.append(Spacer(1, 0.1*inch))
    content.append(Paragraph("Barang yang sudah dibeli tidak dapat ditukar", center_style))
    content.append(Paragraph(f"Dicetak: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", center_style))
    
    # Build PDF
    doc.build(content)
    buffer.seek(0)
    return buffer.getvalue()

def receipt_settings_page():
    """Receipt settings configuration page"""
    import streamlit as st
    
    st.subheader("🧾 Pengaturan Struk")
    
    # Get current settings
    settings = get_receipt_settings()
    
    with st.form("receipt_settings"):
        store_name = st.text_input("Nama Toko", value=settings['store_name'])
        store_address = st.text_area("Alamat Toko", value=settings['store_address'])
        store_phone = st.text_input("Nomor Telepon", value=settings['store_phone'])
        footer_message = st.text_area("Pesan Footer", value=settings['footer_message'])
        
        if st.form_submit_button("💾 Simpan Pengaturan"):
            update_receipt_settings(store_name, store_address, store_phone, footer_message)
            st.success("Pengaturan struk berhasil disimpan!")
            st.rerun()
    
    # Preview section
    st.subheader("🔍 Preview Struk")
    
    if st.button("🔍 Tampilkan Preview Struk"):
        # Create sample receipt data
        sample_data = {
            'transaction_id': 'CONTOH001',
            'items': [
                {'name': 'Keripik Singkong Original', 'quantity': 2, 'price': 12000, 'total': 24000},
                {'name': 'Dodol Betawi', 'quantity': 1, 'price': 22000, 'total': 22000},
                {'name': 'Teh Celup Melati', 'quantity': 3, 'price': 8000, 'total': 24000}
            ],
            'total_amount': 70000,
            'payment_method': 'Tunai',
            'cashier': 'Admin Contoh',
            'timestamp': datetime.now()
        }
        
        # Generate preview receipt
        pdf_data = generate_receipt(sample_data)
        
        st.download_button(
            label="📄 Download Preview Struk (PDF)",
            data=pdf_data,
            file_name=f"preview_struk_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            mime="application/pdf"
        )
