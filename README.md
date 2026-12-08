# Inventory & Stock Alert System

A console-based Inventory & Stock Alert System developed using **Python and MySQL**. This application helps manage product details, monitor stock levels, record stock movements, and identify products that need restocking.

## Features

- **Add Products:** Add new products with SKU, name, category, quantity, reorder level, and unit price.
- **View Products:** Display all available products.
- **Search Products:** Search products using product ID, name, or SKU.
- **Update Products:** Modify product details.
- **Delete Products:** Delete products when stock movement history does not prevent deletion.
- **Stock In:** Increase product quantity and record stock additions.
- **Stock Out:** Reduce product quantity while preventing negative stock.
- **Low Stock Alerts:** Identify products whose quantity reaches or falls below the reorder level.
- **Inventory Report:** View total products, available units, inventory value, and low-stock count.
- **Stock History:** View recorded stock-in and stock-out transactions.

## Technologies Used

- Python
- MySQL
- MySQL Connector for Python

## Project Structure

```text
Inventory_Stock_Alert_System/
│
├── main.py
├── database.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.x
- MySQL Server
- MySQL Workbench (optional)
- Required Python package

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd Inventory-Stock-Alert-System
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Open `database.py` and update the MySQL connection settings with your own credentials.

```python
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "YOUR_MYSQL_PASSWORD"
DB_NAME = "inventory_db"
```

Make sure your MySQL server is running.

The application automatically creates the database and required tables when initialized.

### 5. Run the Application

```bash
python main.py
```

## Sample Output

```text
========================================
     INVENTORY & STOCK ALERT SYSTEM
========================================

1. Add Product
2. View Products
3. Search Product
4. Update Product
5. Delete Product
6. Stock In
7. Stock Out
8. Low Stock Alert
9. Inventory Report
10. Stock History
11. Exit

Enter your choice:
```

## Database Tables

### Products

Stores product information such as product ID, SKU, name, category, quantity, reorder level, and unit price.

### Stock Movements

Stores stock-in and stock-out transaction details, including product ID, movement type, quantity, note, and transaction date.

## Concepts Practised

- Python Object-Oriented Programming
- Classes and Objects
- Functions and Methods
- MySQL Database Connectivity
- SQL Queries
- CRUD Operations
- Exception Handling
- Database Transactions
- Foreign Key Relationships
- Stock Validation and Reporting

## Future Enhancements

- Graphical user interface (GUI)
- Export inventory reports to CSV
- User authentication
- Barcode scanning
- Automated stock notifications

## Author

MCA Student | Python Developer

## License

This project is created for educational and learning purposes.
