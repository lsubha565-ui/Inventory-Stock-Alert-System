
from database import get_connection, initialize_database
from mysql.connector import Error, IntegrityError


class InventorySystem:

    # -------------------------------
    # Helper methods
    # -------------------------------

    def get_integer(self, message, minimum=0):
        while True:
            try:
                value = int(input(message))

                if value < minimum:
                    print(f"Enter a value of at least {minimum}.")
                    continue

                return value

            except ValueError:
                print("Please enter a valid whole number.")

    def get_price(self, message):
        while True:
            try:
                value = float(input(message))

                if value < 0:
                    print("Price cannot be negative.")
                    continue

                return value

            except ValueError:
                print("Please enter a valid price.")

    # -------------------------------
    # 1. Add product
    # -------------------------------

    def add_product(self):
        print("\n--- Add New Product ---")

        sku = input("Enter product SKU: ").strip()
        name = input("Enter product name: ").strip()
        category = input("Enter category: ").strip()

        if not sku or not name:
            print("SKU and product name are required.")
            return

        quantity = self.get_integer("Enter initial quantity: ")
        reorder_level = self.get_integer("Enter reorder level: ")
        price = self.get_price("Enter unit price: ")

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO products
                (sku, name, category, quantity, reorder_level, unit_price)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (sku, name, category, quantity, reorder_level, price))

            product_id = cursor.lastrowid

            # Record initial stock
            if quantity > 0:
                cursor.execute("""
                    INSERT INTO stock_movements
                    (product_id, movement_type, quantity, note)
                    VALUES (%s, 'IN', %s, %s)
                """, (product_id, quantity, "Initial stock"))

            connection.commit()
            print("Product added successfully!")

        except IntegrityError:
            if connection:
                connection.rollback()
            print("This product SKU already exists.")

        except Error as e:
            if connection:
                connection.rollback()
            print("Error:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # -------------------------------
    # 2. View all products
    # -------------------------------

    def view_products(self):
        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute("SELECT * FROM products ORDER BY product_id")
            products = cursor.fetchall()

            if not products:
                print("\nNo products available.")
                return

            print("\n--- Product List ---")

            for product in products:
                print("-" * 45)
                print("ID:", product["product_id"])
                print("SKU:", product["sku"])
                print("Name:", product["name"])
                print("Category:", product["category"])
                print("Quantity:", product["quantity"])
                print("Reorder Level:", product["reorder_level"])
                print("Unit Price:", product["unit_price"])

        except Error as e:
            print("Error:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # -------------------------------
    # 3. Search product
    # -------------------------------

    def search_product(self):
        search = input(
            "\nEnter product ID, name or SKU: "
        ).strip()

        if not search:
            print("Enter a search value.")
            return

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            product_id = int(search) if search.isdigit() else -1

            cursor.execute("""
                SELECT * FROM products
                WHERE product_id = %s
                OR name LIKE %s
                OR sku LIKE %s
            """, (product_id, f"%{search}%", f"%{search}%"))

            products = cursor.fetchall()

            if not products:
                print("Product not found.")
                return

            for product in products:
                print("\nProduct ID:", product["product_id"])
                print("SKU:", product["sku"])
                print("Name:", product["name"])
                print("Quantity:", product["quantity"])
                print("Price:", product["unit_price"])

        except Error as e:
            print("Error:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # -------------------------------
    # 4. Update product
    # -------------------------------

    def update_product(self):
        product_id = self.get_integer("Enter product ID: ", 1)

        print("\nEnter the new product details.")

        name = input("Enter product name: ").strip()
        category = input("Enter category: ").strip()
        reorder_level = self.get_integer("Enter reorder level: ")
        price = self.get_price("Enter unit price: ")

        if not name:
            print("Product name cannot be empty.")
            return

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE products
                SET name = %s,
                    category = %s,
                    reorder_level = %s,
                    unit_price = %s
                WHERE product_id = %s
            """, (name, category, reorder_level, price, product_id))

            if cursor.rowcount == 0:
                print("Product not found.")
            else:
                print("Product updated successfully!")

            connection.commit()

        except Error as e:
            if connection:
                connection.rollback()
            print("Error:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # -------------------------------
    # 5. Delete product
    # -------------------------------

    def delete_product(self):
        product_id = self.get_integer("Enter product ID: ", 1)

        confirm = input(
            "Are you sure you want to delete this product? (yes/no): "
        ).strip().lower()

        if confirm != "yes":
            print("Deletion cancelled.")
            return

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM products
                WHERE product_id = %s
            """, (product_id,))

            if cursor.rowcount == 0:
                print("Product not found.")
            else:
                print("Product deleted successfully!")

            connection.commit()

        except Error as e:
            if connection:
                connection.rollback()

            print(
                "Could not delete product. "
                "It may have existing stock history."
            )
            print("Details:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # -------------------------------
    # 6. Stock In / Stock Out
    # -------------------------------

    def change_stock(self, movement_type):
        product_id = self.get_integer("Enter product ID: ", 1)
        quantity = self.get_integer("Enter quantity: ", 1)
        note = input("Enter note: ").strip()

        connection = None
        cursor = None

        try:
            connection = get_connection()
            connection.start_transaction()

            cursor = connection.cursor(dictionary=True)

            # Lock product row during stock update
            cursor.execute("""
                SELECT quantity FROM products
                WHERE product_id = %s
                FOR UPDATE
            """, (product_id,))

            product = cursor.fetchone()

            if not product:
                print("Product not found.")
                connection.rollback()
                return

            current_quantity = product["quantity"]

            if movement_type == "OUT":
                if quantity > current_quantity:
                    print("Insufficient stock!")
                    connection.rollback()
                    return

                new_quantity = current_quantity - quantity

            else:
                new_quantity = current_quantity + quantity

            cursor.execute("""
                UPDATE products
                SET quantity = %s
                WHERE product_id = %s
            """, (new_quantity, product_id))

            cursor.execute("""
                INSERT INTO stock_movements
                (product_id, movement_type, quantity, note)
                VALUES (%s, %s, %s, %s)
            """, (product_id, movement_type, quantity, note))

            connection.commit()

            print("Stock updated successfully!")
            print("Previous quantity:", current_quantity)
            print("Current quantity:", new_quantity)

            if new_quantity == 0:
                print("ALERT: Product is out of stock!")

            elif new_quantity <= self.get_reorder_level(product_id):
                print("ALERT: Product has reached its reorder level!")

        except Error as e:
            if connection:
                connection.rollback()
            print("Error:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # -------------------------------
    # Helper: Get reorder level
    # -------------------------------

    def get_reorder_level(self, product_id):
        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT reorder_level FROM products
                WHERE product_id = %s
            """, (product_id,))

            result = cursor.fetchone()
            return result[0] if result else 0

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # -------------------------------
    # 7. Low stock alerts
    # -------------------------------

    def low_stock_alert(self):
        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT product_id, sku, name, quantity, reorder_level
                FROM products
                WHERE quantity <= reorder_level
                ORDER BY quantity ASC
            """)

            products = cursor.fetchall()

            print("\n--- Stock Alerts ---")

            if not products:
                print("All products have sufficient stock.")
                return

            for product in products:
                status = (
                    "OUT OF STOCK"
                    if product["quantity"] == 0
                    else "LOW STOCK"
                )

                print("-" * 40)
                print("Product:", product["name"])
                print("SKU:", product["sku"])
                print("Available:", product["quantity"])
                print("Reorder Level:", product["reorder_level"])
                print("Status:", status)

        except Error as e:
            print("Error:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # -------------------------------
    # 8. Inventory report
    # -------------------------------

    def inventory_report(self):
        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    COUNT(*) AS total_products,
                    COALESCE(SUM(quantity), 0) AS total_units,
                    COALESCE(
                        SUM(quantity * unit_price), 0
                    ) AS inventory_value,
                    COALESCE(
                        SUM(CASE
                            WHEN quantity <= reorder_level THEN 1
                            ELSE 0
                        END), 0
                    ) AS low_stock_count
                FROM products
            """)

            report = cursor.fetchone()

            print("\n--- Inventory Report ---")
            print("Total Products:", report["total_products"])
            print("Total Units:", report["total_units"])
            print("Inventory Value:", report["inventory_value"])
            print("Low Stock Products:", report["low_stock_count"])

        except Error as e:
            print("Error:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # -------------------------------
    # 9. Stock movement history
    # -------------------------------

    def stock_history(self):
        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    sm.movement_id,
                    p.name,
                    sm.movement_type,
                    sm.quantity,
                    sm.note,
                    sm.created_at
                FROM stock_movements sm
                JOIN products p
                ON sm.product_id = p.product_id
                ORDER BY sm.movement_id DESC
            """)

            records = cursor.fetchall()

            print("\n--- Stock Movement History ---")

            if not records:
                print("No stock movements found.")
                return

            for record in records:
                print("-" * 45)
                print("Movement ID:", record["movement_id"])
                print("Product:", record["name"])
                print("Type:", record["movement_type"])
                print("Quantity:", record["quantity"])
                print("Note:", record["note"])
                print("Date:", record["created_at"])

        except Error as e:
            print("Error:", e)

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()


# ===================================
# Main menu
# ===================================

def main():

    try:
        initialize_database()
    except Error:
        print("Cannot start application. Check your MySQL settings.")
        return

    inventory = InventorySystem()

    while True:

        print("\n========== INVENTORY MANAGEMENT SYSTEM ==========")
        print("1. Add Product")
        print("2. View Products")
        print("3. Search Product")
        print("4. Update Product")
        print("5. Delete Product")
        print("6. Stock In")
        print("7. Stock Out")
        print("8. Low Stock Alert")
        print("9. Inventory Report")
        print("10. Stock History")
        print("11. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            inventory.add_product()

        elif choice == "2":
            inventory.view_products()

        elif choice == "3":
            inventory.search_product()

        elif choice == "4":
            inventory.update_product()

        elif choice == "5":
            inventory.delete_product()

        elif choice == "6":
            inventory.change_stock("IN")

        elif choice == "7":
            inventory.change_stock("OUT")

        elif choice == "8":
            inventory.low_stock_alert()

        elif choice == "9":
            inventory.inventory_report()

        elif choice == "10":
            inventory.stock_history()

        elif choice == "11":
            print("Thank you for using Inventory System!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
