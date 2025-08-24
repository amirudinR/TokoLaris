# Overview

This is a comprehensive inventory and Point of Sale (POS) system for a souvenir shop built with Streamlit. The application provides complete business management functionality including inventory tracking, sales processing, user authentication, and reporting. It's designed for small to medium retail businesses that need an integrated solution for managing products, processing sales transactions, and generating business insights.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit-based web application with custom CSS styling
- **Page Structure**: Multi-page application with modular components (auth, inventory, POS, reports)
- **Session Management**: Uses Streamlit's session state for user authentication and shopping cart persistence
- **UI Components**: Tab-based navigation with responsive layout and custom styling for better user experience

## Backend Architecture
- **Database**: SQLite for local data persistence with structured schema design
- **Authentication**: Password-based authentication with SHA256 hashing
- **Role-based Access Control**: Admin and sales user roles with different permission levels
- **Modular Design**: Separated concerns across multiple Python modules (auth.py, inventory.py, pos.py, reports.py)

## Data Storage Architecture
- **Primary Database**: SQLite database (`inventory_pos.db`) with the following core tables:
  - Users table: Authentication and role management
  - Products table: Inventory items with pricing, stock levels, and categories
  - Transactions table: Sales transaction records
  - Transaction items table: Line items for each transaction
  - Receipt settings table: Store configuration for receipt generation
- **File Storage**: PDF receipt generation with local file handling
- **Excel Integration**: Import/export functionality for product data

## Business Logic Components
- **Inventory Management**: Full CRUD operations for products with stock tracking and reorder alerts
- **POS System**: Shopping cart functionality with manual and USB barcode scanning support, real-time inventory updates
- **USB Scanner Integration**: Real-time hardware barcode scanner support with auto-detection and processing
- **QRIS Payment System**: Digital payment integration with QR code generation for cashless transactions
- **Discount System**: Flexible discount management with percentage/fixed amounts, minimum purchase requirements
- **Customer Loyalty System**: Customer database with automatic point accumulation and rewards program
- **Cash Management**: Shift-based cash drawer management with cash in/out tracking and variance reports
- **Advanced Features**: Supplier management, purchase orders, expiry date tracking, and multi-outlet support
- **Reporting System**: Comprehensive analytics including sales reports, inventory analysis, and financial summaries
- **Receipt Generation**: PDF receipt creation with customizable store information
- **Store Configuration**: Dynamic store settings with theme customization and payment method configuration

## Security Architecture
- **Authentication**: Username/password authentication with hashed password storage
- **Authorization**: Role-based permissions (admin vs sales) controlling feature access
- **Input Validation**: Data validation for barcodes, prices, and user inputs

# External Dependencies

## Python Libraries
- **streamlit**: Core web application framework
- **sqlite3**: Database connectivity and operations
- **pandas**: Data manipulation and analysis
- **plotly**: Interactive charts and visualizations for reports
- **reportlab**: PDF generation for receipts
- **openpyxl**: Excel file handling for import/export functionality
- **hashlib**: Password hashing for security
- **qrcode**: QR code generation for QRIS payment and transaction barcodes
- **pillow**: Image processing for QR code generation

## Database Dependencies
- **SQLite**: Embedded database engine (no external database server required)
- Local file-based storage with automatic initialization

## Hardware Integration
- **USB Barcode Scanner**: Support for HID-compatible USB barcode scanners
- Compatible with MiniPOS, Honeywell, Zebra, Datalogic, and standard USB HID scanners
- Real-time barcode scanning integration with POS system

## Third-party Services
- **QRIS Integration**: Digital payment system with QR code generation
- No external API integrations or cloud services dependencies
- Completely self-contained application suitable for offline operation