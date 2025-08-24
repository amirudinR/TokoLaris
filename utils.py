import sqlite3
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
import hashlib
import re

def validate_barcode(barcode):
    """Validate barcode format"""
    if not barcode:
        return True  # Empty barcode is allowed
    
    # Basic validation - alphanumeric, length between 3-20 characters
    if not re.match(r'^[A-Za-z0-9]+$', barcode):
        return False
    
    if len(barcode) < 3 or len(barcode) > 20:
        return False
    
    return True

def validate_price(price):
    """Validate price input"""
    try:
        price_float = float(price)
        return price_float >= 0
    except:
        return False

def format_currency(amount):
    """Format currency for display"""
    return f"Rp {amount:,.0f}"

def format_date(date_str):
    """Format date string for display"""
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
        return date_obj.strftime('%d/%m/%Y %H:%M')
    except:
        return date_str

def generate_barcode(prefix="PRD"):
    """Generate unique barcode"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT MAX(id) FROM products")
    max_id = cursor.fetchone()[0] or 0
    conn.close()
    
    return f"{prefix}{max_id + 1:06d}"

def backup_database():
    """Create database backup"""
    try:
        conn = sqlite3.connect('inventory_pos.db')
        
        # Get all tables data
        tables = ['users', 'products', 'transactions', 'transaction_items', 'receipt_settings']
        backup_data = {}
        
        for table in tables:
            df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
            backup_data[table] = df
        
        conn.close()
        
        # Create backup filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f"backup_inventory_{timestamp}.xlsx"
        
        # Create Excel file with multiple sheets
        with pd.ExcelWriter(backup_filename, engine='openpyxl') as writer:
            for table, df in backup_data.items():
                df.to_excel(writer, sheet_name=table, index=False)
        
        return backup_filename
        
    except Exception as e:
        st.error(f"Error creating backup: {str(e)}")
        return None

def get_low_stock_products():
    """Get products with low stock"""
    conn = sqlite3.connect('inventory_pos.db')
    
    df = pd.read_sql_query("""
        SELECT id, name, category, stock, reorder_level
        FROM products 
        WHERE stock <= reorder_level
        ORDER BY stock ASC
    """, conn)
    
    conn.close()
    return df

def get_dashboard_metrics():
    """Get dashboard metrics"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    metrics = {}
    
    # Total products
    cursor.execute("SELECT COUNT(*) FROM products")
    metrics['total_products'] = cursor.fetchone()[0]
    
    # Low stock count
    cursor.execute("SELECT COUNT(*) FROM products WHERE stock <= reorder_level")
    metrics['low_stock_count'] = cursor.fetchone()[0]
    
    # Today's sales
    cursor.execute("""
        SELECT COALESCE(SUM(total_amount), 0) 
        FROM transactions 
        WHERE DATE(created_at) = DATE('now')
    """)
    metrics['today_sales'] = cursor.fetchone()[0]
    
    # Today's transactions
    cursor.execute("""
        SELECT COUNT(*) 
        FROM transactions 
        WHERE DATE(created_at) = DATE('now')
    """)
    metrics['today_transactions'] = cursor.fetchone()[0]
    
    # This month's sales
    cursor.execute("""
        SELECT COALESCE(SUM(total_amount), 0) 
        FROM transactions 
        WHERE strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
    """)
    metrics['month_sales'] = cursor.fetchone()[0]
    
    # Total inventory value
    cursor.execute("SELECT COALESCE(SUM(stock * buy_price), 0) FROM products")
    metrics['inventory_value'] = cursor.fetchone()[0]
    
    conn.close()
    return metrics

def check_stock_alerts():
    """Check for stock alerts and return alerts list"""
    conn = sqlite3.connect('inventory_pos.db')
    
    alerts = []
    
    # Low stock alert
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, stock, reorder_level 
        FROM products 
        WHERE stock <= reorder_level
        ORDER BY stock ASC
    """)
    
    low_stock_items = cursor.fetchall()
    
    for item in low_stock_items:
        if item[1] == 0:  # Out of stock
            alerts.append({
                'type': 'error',
                'message': f"HABIS: {item[0]} - Stok: {item[1]}"
            })
        else:  # Low stock
            alerts.append({
                'type': 'warning',
                'message': f"MENIPIS: {item[0]} - Stok: {item[1]} (Min: {item[2]})"
            })
    
    conn.close()
    return alerts

def get_popular_products(days=30, limit=10):
    """Get most popular products in the last N days"""
    conn = sqlite3.connect('inventory_pos.db')
    
    df = pd.read_sql_query(f"""
        SELECT 
            p.name,
            p.category,
            SUM(ti.quantity) as total_sold,
            SUM(ti.total_price) as total_revenue
        FROM transaction_items ti
        JOIN transactions t ON ti.transaction_id = t.id
        JOIN products p ON ti.product_id = p.id
        WHERE t.created_at >= datetime('now', '-{days} days')
        GROUP BY p.id, p.name, p.category
        ORDER BY total_sold DESC
        LIMIT {limit}
    """, conn)
    
    conn.close()
    return df

def search_products(search_term, category=None, include_out_of_stock=False):
    """Search products with filters"""
    conn = sqlite3.connect('inventory_pos.db')
    
    query = "SELECT * FROM products WHERE 1=1"
    params = []
    
    if search_term:
        query += " AND (name LIKE ? OR barcode LIKE ? OR description LIKE ?)"
        search_pattern = f"%{search_term}%"
        params.extend([search_pattern, search_pattern, search_pattern])
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    if not include_out_of_stock:
        query += " AND stock > 0"
    
    query += " ORDER BY name"
    
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    
    return df

def calculate_profit_margin(buy_price, sell_price):
    """Calculate profit margin percentage"""
    if buy_price <= 0:
        return 0
    
    profit = sell_price - buy_price
    margin = (profit / sell_price) * 100
    return margin

def get_sales_summary(start_date, end_date):
    """Get sales summary for date range"""
    conn = sqlite3.connect('inventory_pos.db')
    
    summary = pd.read_sql_query(f"""
        SELECT 
            COUNT(*) as transaction_count,
            SUM(total_amount) as total_sales,
            AVG(total_amount) as avg_transaction_value,
            MIN(total_amount) as min_transaction,
            MAX(total_amount) as max_transaction
        FROM transactions
        WHERE DATE(created_at) BETWEEN '{start_date}' AND '{end_date}'
    """, conn)
    
    conn.close()
    return summary.iloc[0].to_dict() if not summary.empty else {}

def export_data_csv(table_name):
    """Export table data to CSV"""
    conn = sqlite3.connect('inventory_pos.db')
    
    try:
        df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
        csv = df.to_csv(index=False)
        return csv
    except Exception as e:
        st.error(f"Error exporting {table_name}: {str(e)}")
        return None
    finally:
        conn.close()

def clean_old_data(days_to_keep=90):
    """Clean old transaction data (keep only recent transactions)"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    try:
        # Get old transaction IDs
        cursor.execute(f"""
            SELECT id FROM transactions 
            WHERE created_at < datetime('now', '-{days_to_keep} days')
        """)
        old_transaction_ids = [row[0] for row in cursor.fetchall()]
        
        if old_transaction_ids:
            # Delete transaction items first (foreign key constraint)
            placeholders = ','.join('?' * len(old_transaction_ids))
            cursor.execute(f"""
                DELETE FROM transaction_items 
                WHERE transaction_id IN ({placeholders})
            """, old_transaction_ids)
            
            # Delete transactions
            cursor.execute(f"""
                DELETE FROM transactions 
                WHERE id IN ({placeholders})
            """, old_transaction_ids)
            
            conn.commit()
            return len(old_transaction_ids)
        
        return 0
        
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_system_info():
    """Get system information"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    info = {}
    
    # Database file size
    import os
    if os.path.exists('inventory_pos.db'):
        info['db_size'] = os.path.getsize('inventory_pos.db')
    
    # Record counts
    tables = ['users', 'products', 'transactions', 'transaction_items']
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        info[f'{table}_count'] = cursor.fetchone()[0]
    
    # Oldest and newest transaction dates
    cursor.execute("SELECT MIN(created_at), MAX(created_at) FROM transactions")
    dates = cursor.fetchone()
    info['oldest_transaction'] = dates[0]
    info['newest_transaction'] = dates[1]
    
    conn.close()
    return info
