
import mysql.connector
from mysql.connector import Error

# Change these details according to your MySQL setup
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "YOUR_MYSQL_PASSWORD"
DB_NAME = "inventory_db"


def get_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )


def initialize_database():
    try:
        # Connect to MySQL server first
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )

        cursor = connection.cursor()

        # Create database
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {DB_NAME}"
        )

        cursor.close()
        connection.close()

        # Connect to the newly created database
        connection = get_connection()
        cursor = connection.cursor()

        # Products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INT AUTO_INCREMENT PRIMARY KEY,
                sku VARCHAR(50) UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                category VARCHAR(100),
                quantity INT NOT NULL DEFAULT 0,
                reorder_level INT NOT NULL DEFAULT 5,
                unit_price DECIMAL(10,2) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                CHECK (quantity >= 0),
                CHECK (reorder_level >= 0),
                CHECK (unit_price >= 0)
            )
        """)

        # Stock movement history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_movements (
                movement_id INT AUTO_INCREMENT PRIMARY KEY,
                product_id INT NOT NULL,
                movement_type ENUM('IN', 'OUT') NOT NULL,
                quantity INT NOT NULL,
                note VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (product_id)
                REFERENCES products(product_id)
                ON DELETE RESTRICT,

                CHECK (quantity > 0)
            )
        """)

        connection.commit()

        print("Database and tables created successfully!")

        cursor.close()
        connection.close()

    except Error as e:
        print("Database initialization error:", e)
        raise
