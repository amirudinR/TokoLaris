import sqlite3
import os
import hashlib

def init_database():
    """Initialize the SQLite database with required tables"""
    conn = sqlite3.connect('inventory_pos.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'sales',
            fullname TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            barcode TEXT UNIQUE,
            buy_price REAL NOT NULL DEFAULT 0,
            sell_price REAL NOT NULL DEFAULT 0,
            stock INTEGER NOT NULL DEFAULT 0,
            reorder_level INTEGER DEFAULT 10,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Transactions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            customer_id INTEGER,
            total_amount REAL NOT NULL,
            payment_method TEXT DEFAULT 'cash',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (customer_id) REFERENCES customers (id)
        )
    ''')
    
    # Transaction items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transaction_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id INTEGER,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_price REAL NOT NULL,
            FOREIGN KEY (transaction_id) REFERENCES transactions (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Receipt settings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS receipt_settings (
            id INTEGER PRIMARY KEY,
            store_name TEXT DEFAULT 'Toko Oleh-oleh',
            store_address TEXT DEFAULT '',
            store_phone TEXT DEFAULT '',
            footer_message TEXT DEFAULT 'Terima kasih atas kunjungan Anda!',
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Store settings table (untuk pengaturan umum toko)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS store_settings (
            id INTEGER PRIMARY KEY,
            store_name TEXT DEFAULT 'Toko Oleh-oleh Nusantara',
            store_tagline TEXT DEFAULT 'Oleh-oleh Khas Nusantara',
            qris_enabled BOOLEAN DEFAULT 0,
            qris_merchant_id TEXT DEFAULT '',
            auto_print_enabled BOOLEAN DEFAULT 0,
            theme_color TEXT DEFAULT '#2E86AB',
            logo_url TEXT DEFAULT '',
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create default admin user if not exists
    cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
    if cursor.fetchone()[0] == 0:
        admin_password = hashlib.sha256('admin123'.encode()).hexdigest()
        cursor.execute('''
            INSERT INTO users (username, password_hash, role, fullname)
            VALUES (?, ?, ?, ?)
        ''', ('admin', admin_password, 'admin', 'Administrator'))
    
    # Create default receipt settings if not exists
    cursor.execute("SELECT COUNT(*) FROM receipt_settings")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO receipt_settings (id, store_name, store_address, store_phone, footer_message)
            VALUES (1, 'Toko Oleh-oleh Nusantara', 'Jl. Raya Oleh-oleh No. 123, Jakarta 12345', '021-1234567', 'Terima kasih atas kunjungan Anda! Sampai jumpa lagi!')
        ''')
    
    # Create default store settings if not exists
    cursor.execute("SELECT COUNT(*) FROM store_settings")
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
            INSERT INTO store_settings (id, store_name, store_tagline, qris_enabled, theme_color)
            VALUES (1, 'Toko Oleh-oleh Nusantara', 'Oleh-oleh Khas Nusantara Terpercaya', 0, '#2E86AB')
        ''')
    
    # Create some sample product categories and products
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        sample_products = [
            ('Keripik Singkong Original', 'Snack', 'KB001', 8000, 12000, 50, 10, 'Keripik singkong renyah original'),
            ('Keripik Singkong Balado', 'Snack', 'KB002', 8500, 13000, 30, 10, 'Keripik singkong rasa balado'),
            ('Dodol Betawi', 'Snack', 'DB001', 15000, 22000, 25, 5, 'Dodol khas Betawi asli'),
            ('Es Krim Durian', 'Frozen Food', 'EK001', 12000, 18000, 20, 5, 'Es krim rasa durian premium'),
            ('Teh Celup Melati', 'Minuman', 'TC001', 5000, 8000, 100, 20, 'Teh celup rasa melati'),
            ('Kopi Arabica Gayo', 'Minuman', 'KA001', 25000, 35000, 15, 5, 'Kopi arabica premium dari Gayo'),
        ]
        
        cursor.executemany('''
            INSERT INTO products (name, category, barcode, buy_price, sell_price, stock, reorder_level, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_products)
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_database()
