import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

def reports_page():
    """Reports and analytics page"""
    st.subheader("📈 Laporan & Analisis")
    
    # Check admin access
    from auth import require_admin
    require_admin()
    
    tabs = st.tabs(["📊 Dashboard", "💰 Penjualan", "📦 Inventory", "💵 Keuangan", "🔄 Riwayat Transaksi"])
    
    with tabs[0]:
        dashboard_report()
    
    with tabs[1]:
        sales_report()
    
    with tabs[2]:
        inventory_report()
    
    with tabs[3]:
        financial_report()
    
    with tabs[4]:
        transaction_history()

def dashboard_report():
    """Main dashboard with key metrics"""
    st.subheader("Dashboard Utama")
    
    # Date range selector
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Tanggal Mulai", datetime.now() - timedelta(days=30))
    with col2:
        end_date = st.date_input("Tanggal Akhir", datetime.now())
    
    conn = sqlite3.connect('inventory_pos.db')
    
    # Key metrics
    metrics_query = f"""
        SELECT 
            COUNT(*) as total_transactions,
            COALESCE(SUM(total_amount), 0) as total_sales,
            COALESCE(AVG(total_amount), 0) as avg_transaction,
            COUNT(DISTINCT user_id) as active_cashiers
        FROM transactions 
        WHERE DATE(created_at) BETWEEN '{start_date}' AND '{end_date}'
    """
    
    metrics = pd.read_sql_query(metrics_query, conn).iloc[0]
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Transaksi", f"{metrics['total_transactions']:,}")
    
    with col2:
        st.metric("Total Penjualan", f"Rp {metrics['total_sales']:,.0f}")
    
    with col3:
        st.metric("Rata-rata per Transaksi", f"Rp {metrics['avg_transaction']:,.0f}")
    
    with col4:
        st.metric("Kasir Aktif", int(metrics['active_cashiers']))
    
    # Sales trend chart
    st.subheader("Tren Penjualan Harian")
    
    daily_sales_query = f"""
        SELECT 
            DATE(created_at) as date,
            COUNT(*) as transactions,
            SUM(total_amount) as total_sales
        FROM transactions 
        WHERE DATE(created_at) BETWEEN '{start_date}' AND '{end_date}'
        GROUP BY DATE(created_at)
        ORDER BY DATE(created_at)
    """
    
    daily_sales = pd.read_sql_query(daily_sales_query, conn)
    
    if not daily_sales.empty:
        fig = px.line(daily_sales, x='date', y='total_sales', 
                     title='Penjualan Harian',
                     labels={'total_sales': 'Penjualan (Rp)', 'date': 'Tanggal'})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Tidak ada data penjualan untuk periode ini")
    
    # Top products
    st.subheader("Produk Terlaris")
    
    top_products_query = f"""
        SELECT 
            p.name,
            p.category,
            SUM(ti.quantity) as total_sold,
            SUM(ti.total_price) as total_revenue
        FROM transaction_items ti
        JOIN transactions t ON ti.transaction_id = t.id
        JOIN products p ON ti.product_id = p.id
        WHERE DATE(t.created_at) BETWEEN '{start_date}' AND '{end_date}'
        GROUP BY p.id, p.name, p.category
        ORDER BY total_sold DESC
        LIMIT 10
    """
    
    top_products = pd.read_sql_query(top_products_query, conn)
    
    if not top_products.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(top_products, x='total_sold', y='name', 
                        orientation='h', title='Produk Terlaris (Qty)')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(top_products, x='total_revenue', y='name', 
                        orientation='h', title='Produk Terlaris (Revenue)')
            st.plotly_chart(fig, use_container_width=True)
    
    conn.close()

def sales_report():
    """Detailed sales report"""
    st.subheader("Laporan Penjualan Detail")
    
    # Date range and filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        start_date = st.date_input("Dari Tanggal", datetime.now() - timedelta(days=7), key="sales_start")
    
    with col2:
        end_date = st.date_input("Sampai Tanggal", datetime.now(), key="sales_end")
    
    with col3:
        # Get cashiers for filter
        conn = sqlite3.connect('inventory_pos.db')
        cashiers = pd.read_sql_query("SELECT DISTINCT username FROM users WHERE role IN ('admin', 'sales')", conn)
        cashier_options = ["Semua"] + cashiers['username'].tolist()
        selected_cashier = st.selectbox("Kasir", cashier_options)
        conn.close()
    
    # Build query
    conn = sqlite3.connect('inventory_pos.db')
    
    query = f"""
        SELECT 
            t.id,
            t.total_amount,
            t.payment_method,
            t.created_at,
            u.username as cashier,
            COUNT(ti.id) as item_count
        FROM transactions t
        LEFT JOIN users u ON t.user_id = u.id
        LEFT JOIN transaction_items ti ON t.id = ti.transaction_id
        WHERE DATE(t.created_at) BETWEEN '{start_date}' AND '{end_date}'
    """
    
    params = []
    if selected_cashier != "Semua":
        query += " AND u.username = ?"
        params.append(selected_cashier)
    
    query += " GROUP BY t.id ORDER BY t.created_at DESC"
    
    sales_data = pd.read_sql_query(query, conn, params=params)
    
    if not sales_data.empty:
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Transaksi", len(sales_data))
        
        with col2:
            st.metric("Total Penjualan", f"Rp {sales_data['total_amount'].sum():,.0f}")
        
        with col3:
            st.metric("Rata-rata Transaksi", f"Rp {sales_data['total_amount'].mean():,.0f}")
        
        with col4:
            st.metric("Total Item Terjual", int(sales_data['item_count'].sum()))
        
        # Payment method breakdown
        payment_breakdown = sales_data.groupby('payment_method')['total_amount'].sum().reset_index()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(payment_breakdown, values='total_amount', names='payment_method',
                        title='Breakdown Metode Pembayaran')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Hourly sales pattern
            sales_data['hour'] = pd.to_datetime(sales_data['created_at']).dt.hour
            hourly_sales = sales_data.groupby('hour')['total_amount'].sum().reset_index()
            
            fig = px.bar(hourly_sales, x='hour', y='total_amount',
                        title='Pola Penjualan per Jam')
            st.plotly_chart(fig, use_container_width=True)
        
        # Detailed transaction list
        st.subheader("Detail Transaksi")
        
        # Format for display
        display_data = sales_data[['id', 'total_amount', 'payment_method', 'created_at', 'cashier', 'item_count']].copy()
        display_data['total_amount'] = display_data['total_amount'].apply(lambda x: f"Rp {x:,.0f}")
        display_data.columns = ['ID', 'Total', 'Pembayaran', 'Waktu', 'Kasir', 'Jumlah Item']
        
        st.dataframe(display_data, use_container_width=True)
        
        # Export option
        csv = sales_data.to_csv(index=False)
        st.download_button(
            label="📥 Export ke CSV",
            data=csv,
            file_name=f"laporan_penjualan_{start_date}_to_{end_date}.csv",
            mime="text/csv"
        )
    
    else:
        st.info("Tidak ada data penjualan untuk periode yang dipilih")
    
    conn.close()

def inventory_report():
    """Inventory analysis and reports"""
    st.subheader("Analisis Inventory")
    
    conn = sqlite3.connect('inventory_pos.db')
    
    # Inventory summary
    inventory_summary = pd.read_sql_query("""
        SELECT 
            category,
            COUNT(*) as product_count,
            SUM(stock) as total_stock,
            SUM(stock * buy_price) as stock_value,
            AVG(stock) as avg_stock
        FROM products
        GROUP BY category
        ORDER BY stock_value DESC
    """, conn)
    
    if not inventory_summary.empty:
        st.subheader("Ringkasan per Kategori")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(inventory_summary, values='stock_value', names='category',
                        title='Nilai Inventory per Kategori')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(inventory_summary, x='category', y='product_count',
                        title='Jumlah Produk per Kategori')
            st.plotly_chart(fig, use_container_width=True)
        
        # Display summary table
        display_summary = inventory_summary.copy()
        display_summary['stock_value'] = display_summary['stock_value'].apply(lambda x: f"Rp {x:,.0f}")
        display_summary.columns = ['Kategori', 'Jumlah Produk', 'Total Stok', 'Nilai Stok', 'Rata-rata Stok']
        st.dataframe(display_summary, use_container_width=True)
    
    # Stock alerts
    st.subheader("Alert Stok")
    
    low_stock = pd.read_sql_query("""
        SELECT name, category, stock, reorder_level, (reorder_level - stock) as shortage
        FROM products 
        WHERE stock <= reorder_level
        ORDER BY shortage DESC
    """, conn)
    
    if not low_stock.empty:
        st.warning(f"⚠️ {len(low_stock)} produk perlu restok!")
        st.dataframe(low_stock, use_container_width=True)
    else:
        st.success("✅ Semua produk memiliki stok yang cukup")
    
    # ABC Analysis (based on sales data)
    st.subheader("Analisis ABC Produk (30 hari terakhir)")
    
    abc_analysis = pd.read_sql_query("""
        SELECT 
            p.name,
            p.category,
            p.stock,
            COALESCE(SUM(ti.quantity), 0) as total_sold,
            COALESCE(SUM(ti.total_price), 0) as total_revenue
        FROM products p
        LEFT JOIN transaction_items ti ON p.id = ti.product_id
        LEFT JOIN transactions t ON ti.transaction_id = t.id
        WHERE t.created_at IS NULL OR t.created_at >= datetime('now', '-30 days')
        GROUP BY p.id, p.name, p.category, p.stock
        ORDER BY total_revenue DESC
    """, conn)
    
    if not abc_analysis.empty and abc_analysis['total_revenue'].sum() > 0:
        # Calculate ABC classification
        abc_analysis['revenue_cumsum'] = abc_analysis['total_revenue'].cumsum()
        total_revenue = abc_analysis['total_revenue'].sum()
        abc_analysis['revenue_percentage'] = (abc_analysis['revenue_cumsum'] / total_revenue) * 100
        
        # Assign ABC categories
        def assign_abc_category(percentage):
            if percentage <= 80:
                return 'A (Top 80%)'
            elif percentage <= 95:
                return 'B (80-95%)'
            else:
                return 'C (95-100%)'
        
        abc_analysis['abc_category'] = abc_analysis['revenue_percentage'].apply(assign_abc_category)
        
        # ABC distribution chart
        abc_count = abc_analysis['abc_category'].value_counts().reset_index()
        abc_count.columns = ['category', 'count']
        
        fig = px.bar(abc_count, x='category', y='count',
                    title='Distribusi Kategori ABC')
        st.plotly_chart(fig, use_container_width=True)
        
        # Show ABC analysis table
        display_abc = abc_analysis[['name', 'category', 'total_sold', 'total_revenue', 'abc_category']].copy()
        display_abc['total_revenue'] = display_abc['total_revenue'].apply(lambda x: f"Rp {x:,.0f}")
        display_abc.columns = ['Produk', 'Kategori', 'Terjual', 'Revenue', 'ABC']
        st.dataframe(display_abc, use_container_width=True)
    
    conn.close()

def financial_report():
    """Financial analysis and profit reports"""
    st.subheader("Laporan Keuangan")
    
    # Date range selector
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Tanggal Mulai", datetime.now() - timedelta(days=30), key="fin_start")
    with col2:
        end_date = st.date_input("Tanggal Akhir", datetime.now(), key="fin_end")
    
    conn = sqlite3.connect('inventory_pos.db')
    
    # Profit analysis
    profit_query = f"""
        SELECT 
            DATE(t.created_at) as date,
            SUM(ti.total_price) as total_revenue,
            SUM(ti.quantity * p.buy_price) as total_cost,
            SUM(ti.total_price - (ti.quantity * p.buy_price)) as total_profit
        FROM transactions t
        JOIN transaction_items ti ON t.id = ti.transaction_id
        JOIN products p ON ti.product_id = p.id
        WHERE DATE(t.created_at) BETWEEN '{start_date}' AND '{end_date}'
        GROUP BY DATE(t.created_at)
        ORDER BY DATE(t.created_at)
    """
    
    profit_data = pd.read_sql_query(profit_query, conn)
    
    if not profit_data.empty:
        # Summary metrics
        total_revenue = profit_data['total_revenue'].sum()
        total_cost = profit_data['total_cost'].sum()
        total_profit = profit_data['total_profit'].sum()
        profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Pendapatan", f"Rp {total_revenue:,.0f}")
        
        with col2:
            st.metric("Total Biaya", f"Rp {total_cost:,.0f}")
        
        with col3:
            st.metric("Total Keuntungan", f"Rp {total_profit:,.0f}")
        
        with col4:
            st.metric("Margin Keuntungan", f"{profit_margin:.1f}%")
        
        # Profit trend chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=profit_data['date'], 
            y=profit_data['total_revenue'],
            mode='lines+markers',
            name='Pendapatan',
            line=dict(color='green')
        ))
        
        fig.add_trace(go.Scatter(
            x=profit_data['date'], 
            y=profit_data['total_cost'],
            mode='lines+markers',
            name='Biaya',
            line=dict(color='red')
        ))
        
        fig.add_trace(go.Scatter(
            x=profit_data['date'], 
            y=profit_data['total_profit'],
            mode='lines+markers',
            name='Keuntungan',
            line=dict(color='blue')
        ))
        
        fig.update_layout(
            title='Tren Keuangan Harian',
            xaxis_title='Tanggal',
            yaxis_title='Jumlah (Rp)',
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Product profitability
        st.subheader("Profitabilitas per Produk")
        
        product_profit_query = f"""
            SELECT 
                p.name,
                p.category,
                SUM(ti.quantity) as total_sold,
                SUM(ti.total_price) as total_revenue,
                SUM(ti.quantity * p.buy_price) as total_cost,
                SUM(ti.total_price - (ti.quantity * p.buy_price)) as total_profit,
                CASE 
                    WHEN SUM(ti.total_price) > 0 
                    THEN (SUM(ti.total_price - (ti.quantity * p.buy_price)) / SUM(ti.total_price)) * 100
                    ELSE 0 
                END as profit_margin
            FROM transactions t
            JOIN transaction_items ti ON t.id = ti.transaction_id
            JOIN products p ON ti.product_id = p.id
            WHERE DATE(t.created_at) BETWEEN '{start_date}' AND '{end_date}'
            GROUP BY p.id, p.name, p.category
            ORDER BY total_profit DESC
            LIMIT 20
        """
        
        product_profit = pd.read_sql_query(product_profit_query, conn)
        
        if not product_profit.empty:
            # Top profitable products chart
            fig = px.bar(product_profit.head(10), 
                        x='total_profit', y='name',
                        orientation='h',
                        title='Top 10 Produk Paling Menguntungkan')
            st.plotly_chart(fig, use_container_width=True)
            
            # Product profitability table
            display_profit = product_profit.copy()
            display_profit['total_revenue'] = display_profit['total_revenue'].apply(lambda x: f"Rp {x:,.0f}")
            display_profit['total_cost'] = display_profit['total_cost'].apply(lambda x: f"Rp {x:,.0f}")
            display_profit['total_profit'] = display_profit['total_profit'].apply(lambda x: f"Rp {x:,.0f}")
            display_profit['profit_margin'] = display_profit['profit_margin'].apply(lambda x: f"{x:.1f}%")
            
            display_profit.columns = ['Produk', 'Kategori', 'Terjual', 'Pendapatan', 'Biaya', 'Keuntungan', 'Margin']
            st.dataframe(display_profit, use_container_width=True)
            
            # Export financial report
            csv = product_profit.to_csv(index=False)
            st.download_button(
                label="📥 Export Laporan Keuangan",
                data=csv,
                file_name=f"laporan_keuangan_{start_date}_to_{end_date}.csv",
                mime="text/csv"
            )
    else:
        st.info("Tidak ada data transaksi untuk periode yang dipilih")
    
    conn.close()

def transaction_history():
    """Detailed transaction history"""
    st.subheader("Riwayat Transaksi Detail")
    
    conn = sqlite3.connect('inventory_pos.db')
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Date filter
        date_filter = st.date_input("Tanggal", datetime.now(), key="history_date")
    
    with col2:
        # Cashier filter
        cashiers = pd.read_sql_query("SELECT DISTINCT username FROM users", conn)
        cashier_options = ["Semua"] + cashiers['username'].tolist()
        selected_cashier = st.selectbox("Kasir", cashier_options, key="history_cashier")
    
    with col3:
        # Transaction ID search
        transaction_search = st.text_input("Cari ID Transaksi", placeholder="Masukkan ID")
    
    # Build query
    query = """
        SELECT 
            t.id as transaction_id,
            t.total_amount,
            t.payment_method,
            t.created_at,
            u.username as cashier,
            p.name as product_name,
            ti.quantity,
            ti.unit_price,
            ti.total_price
        FROM transactions t
        LEFT JOIN users u ON t.user_id = u.id
        LEFT JOIN transaction_items ti ON t.id = ti.transaction_id
        LEFT JOIN products p ON ti.product_id = p.id
        WHERE 1=1
    """
    
    params = []
    
    if date_filter:
        query += " AND DATE(t.created_at) = ?"
        params.append(str(date_filter))
    
    if selected_cashier != "Semua":
        query += " AND u.username = ?"
        params.append(selected_cashier)
    
    if transaction_search:
        query += " AND t.id = ?"
        params.append(int(transaction_search) if transaction_search.isdigit() else 0)
    
    query += " ORDER BY t.created_at DESC, t.id DESC"
    
    transaction_data = pd.read_sql_query(query, conn, params=params)
    
    if not transaction_data.empty:
        # Group by transaction for display
        transactions = transaction_data.groupby(['transaction_id', 'total_amount', 'payment_method', 'created_at', 'cashier']).agg({
            'product_name': lambda x: ', '.join(x.dropna()) if x.dropna().any() else 'No items',
            'quantity': 'sum'
        }).reset_index()
        
        st.write(f"Ditemukan {len(transactions)} transaksi")
        
        # Display transactions
        for _, trans in transactions.iterrows():
            with st.expander(f"Transaksi #{trans['transaction_id']} - {trans['created_at']} - Rp {trans['total_amount']:,.0f}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Kasir:** {trans['cashier']}")
                    st.write(f"**Metode Pembayaran:** {trans['payment_method']}")
                    st.write(f"**Total Item:** {int(trans['quantity'])}")
                
                with col2:
                    st.write(f"**Total:** Rp {trans['total_amount']:,.0f}")
                    st.write(f"**Waktu:** {trans['created_at']}")
                
                # Show transaction items
                trans_items = transaction_data[transaction_data['transaction_id'] == trans['transaction_id']]
                if not trans_items.empty and trans_items['product_name'].notna().any():
                    st.write("**Detail Item:**")
                    for _, item in trans_items.iterrows():
                        if pd.notna(item['product_name']):
                            st.write(f"• {item['product_name']} - {int(item['quantity'])} x Rp {item['unit_price']:,.0f} = Rp {item['total_price']:,.0f}")
        
        # Export option
        csv = transaction_data.to_csv(index=False)
        st.download_button(
            label="📥 Export Riwayat Transaksi",
            data=csv,
            file_name=f"riwayat_transaksi_{date_filter}.csv",
            mime="text/csv"
        )
    
    else:
        st.info("Tidak ada transaksi ditemukan untuk filter yang dipilih")
    
    conn.close()
