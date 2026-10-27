import mysql.connector
from mysql.connector import Error
from getpass import getpass

class Shop:
    def __init__(self):
        password = getpass("Enter Mysql password: ")
        try:
            self.conn = mysql.connector.connect(
                host="localhost",
                port="3306",
                user="root",
                password=password
            )

            if self.conn.is_connected():
                self.cursor = self.conn.cursor()
            self.cursor.execute("CREATE DATABASE IF NOT EXISTS SHOP")
            self.cursor.execute("USE SHOP")
            print("Database created....")
            self.create_table()
        except Error as e:
            print("Error connecting to MySQL:", e)
            return

    def create_table(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(200) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL
            )""")

            cursor.execute("""CREATE TABLE IF NOT EXISTS products (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                price INT NOT NULL,
                stock INT NOT NULL
            )""")

            cursor.execute("""CREATE TABLE IF NOT EXISTS orders (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                product_id INT NOT NULL,
                quantity INT NOT NULL,
                total_price INT NOT NULL,
                order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )""")
            self.conn.commit()
            print("Tables created successfully.")
        except Error as e:
            print("Table creation error:", e)
        finally:
            cursor.close()

    def register(self):
        cursor = self.conn.cursor()
        print("Enter User Details: ")
        name = input("Enter Name: ")
        email = input("Enter Email: ")
        password = getpass("Enter Password: ")

        if not name or not email or not password:
            print("All fields are required. Please try again.")
            return
        try:
            cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
            self.conn.commit()
            print("Registered successfully")
        except Error as e:
            print("Error registering user:", e)
        finally:
            cursor.close()

    def login(self):
        cursor = self.conn.cursor()
        email = input("Enter Email: ")
        password = getpass("Enter Password: ")

        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
        user = cursor.fetchone()
        cursor.close()

        if user:
            print(f"Login successful. Welcome, {user[1]}!")
            return user[0]  
        else:
            print("Invalid email or password.")
            return None

    def add_product(self):
        cursor = self.conn.cursor()
        print("--Enter Product Details--")
        name = input("Enter Product Name: ")
        try:
            price = int(input("Enter Product Price: "))
            stock = int(input("Enter Product Stock: "))
        except ValueError:
            print("Invalid input. Please enter valid numbers.")
            return
        cursor.execute("INSERT INTO products (name, price, stock) VALUES (%s, %s, %s)", (name, price, stock))
        self.conn.commit()
        print("Product Inserted....")

    def view_products(self):
        cursor = self.conn.cursor()
        try:
            cursor.execute("SELECT * FROM products")
            data = cursor.fetchall()
            print("--Displaying Products--")

            if not data:
                print("No products found in the database.")
            for i in data:
                print(i)
        except Exception as e:
            print("Error viewing products:", e)
        finally:
            cursor.close()


    def update_product(self):
        cursor = self.conn.cursor()
        try:
            product_id = int(input("Enter Product ID to Update: "))
            price = int(input("Enter Price To Update: "))
            stock = int(input("Enter Stock To Update: "))
        except ValueError:
            print("Invalid input. Please enter valid numbers.")
            cursor.close()
            return
        try:
            cursor.execute("UPDATE products SET price=%s, stock=%s WHERE id=%s", (price, stock, product_id))
            self.conn.commit()
            print("Product updated successfully")
        except Exception as e:
            print("Error updating product:", e)
        finally:
            cursor.close()


    def delete_product(self):
        cursor = self.conn.cursor()
        try:
            product_id = int(input("Enter product id to Delete: "))
        except ValueError:
            print("Invalid id Please enter a valid product ID.")
            cursor.close()
            return
        try:
            cursor.execute("DELETE orders FROM orders INNER JOIN products ON orders.product_id = products.id WHERE products.id = %s", (product_id,))
            cursor.execute("DELETE FROM products WHERE id = %s", (product_id,))
            self.conn.commit()
            print("Product deleted successfully.")
        except Exception as e:
            print("Error deleting product:", e)
        finally:
            cursor.close()

    def place_order(self, user_id):
        cursor = self.conn.cursor()
        try:
            product_id = int(input("Enter Product ID: "))
            quantity = int(input("Enter Quantity: "))
            if quantity <= 0:
                print("Quantity must be greater than 0.")
                cursor.close()
                return
        except ValueError:
            print("Invalid input. Please enter valid numbers.")
            cursor.close()
            return

        try:
            cursor.execute("SELECT price, stock FROM products WHERE id = %s", (product_id,))
            product = cursor.fetchone()

            if not product:
                print("Product not found.")
                cursor.close()
                return
            
            price = product[0]
            current_stock = product[1]

            if current_stock < quantity:
                     print("Insufficient stock available.")
                     cursor.close()
                     return
            
            total_price = price * quantity

            cursor.execute("INSERT INTO orders (user_id, product_id, quantity, total_price) VALUES (%s, %s, %s, %s)",
                       (user_id, product_id, quantity, total_price))
            cursor.execute("UPDATE products SET stock = stock - %s WHERE id = %s", (quantity, product_id))
            self.conn.commit()
            print("Order placed successfully.")
        except Exception as e:
            print("Error placing order:", e)
        finally:
            cursor.close()

if __name__ == "__main__":
    shop = Shop()
    logged_in_user_id = None

    while True:
        print("1. Register User")
        print("2. Login User")
        print("3. Add Product")
        print("4. View Products")
        print("5. Update Product")
        print("6. Delete Product")
        print("7. Place Order")
        print("8. Exit")

        choice = input("Enter your choice: ")

        if choice == '1':
            shop.register()
        elif choice == '2':
            logged_in_user_id = shop.login()
        elif choice == '3':
            shop.add_product()
        elif choice == '4':
            shop.view_products()
        elif choice == '5':
            shop.update_product()
        elif choice == '6':
            shop.delete_product()
        elif choice == '7':
            if logged_in_user_id is None:
                print("You must be logged in to place an order.")
            else:
                shop.place_order(logged_in_user_id)
        elif choice == '8':
            print("Exiting the program.")
            break
        else:
            print("Invalid choice. Please try again.")