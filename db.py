import pymysql


def connection():
    return pymysql.connect(
        user="root",
        host="localhost",
        passwd="root",
        database="shoes",
        cursorclass=pymysql.cursors.DictCursor
    )


def get_user(login, pwd):
    conn = connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT u.*, r.role_name
        FROM users u
        JOIN roles r ON u.role_id = r.role_id
        WHERE u.login = %s AND u.password = %s
    """, (login, pwd))
    return cur.fetchone()


def get_products():
    conn = connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT products.*, suppliers.*, manufacturers.*, categories.*
        FROM products
                 JOIN suppliers ON products.supplier_id = suppliers.supplier_id
                 JOIN manufacturers ON products.manufacturer_id = manufacturers.manufacturer_id
                 JOIN categories ON products.category_id = categories.category_id
        """
    )

    return cur.fetchall()

def orders_db():
    conn = connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT orders.*, products.*, order_statuses.*, pickup_points.*, order_items.*
        FROM orders
                 JOIN order_items ON orders.order_id = order_items.order_id
                 JOIN products ON order_items.product_id = products.product_id
                 JOIN order_statuses ON orders.status_id = order_statuses.status_id
                 JOIN pickup_points ON orders.pickup_point_id = pickup_points.pickup_point_id
        """
    )
    return cur.fetchall()

def supplier_load():
    conn = connection()
    cur = conn.cursor()
    cur.execute("""
                SELECT *
                FROM suppliers
                """)
    return cur.fetchall()

def get_categories():
    conn = connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM categories")
    return cur.fetchall()


def get_manufacturers():
    conn = connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM manufacturers")
    return cur.fetchall()


def get_suppliers():
    conn = connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM suppliers")
    return cur.fetchall()


def get_product_by_id(product_id):
    conn = connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT products.*, suppliers.supplier_name, manufacturers.manufacturer_name,
               categories.category_name
        FROM products
        JOIN suppliers ON products.supplier_id = suppliers.supplier_id
        JOIN manufacturers ON products.manufacturer_id = manufacturers.manufacturer_id
        JOIN categories ON products.category_id = categories.category_id
        WHERE products.product_id = %s
    """, (product_id,))
    return cur.fetchone()


def product_in_orders(product_id):
    conn = connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS cnt FROM order_items WHERE product_id = %s", (product_id,))
    row = cur.fetchone()
    return row['cnt'] > 0


def add_product(data):
    conn = connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO products
            (product_name, unit, price, stock_quantity, discount_percent,
             description, category_id, manufacturer_id, supplier_id, photo_file)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        data['product_name'], data['unit'], data['price'],
        data['stock_quantity'], data['discount_percent'], data['description'],
        data['category_id'], data['manufacturer_id'], data['supplier_id'],
        data['photo_file']
    ))
    conn.commit()


def update_product(product_id, data):
    conn = connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE products SET
            product_name=%s, unit=%s, price=%s, stock_quantity=%s,
            discount_percent=%s, description=%s, category_id=%s,
            manufacturer_id=%s, supplier_id=%s, photo_file=%s
        WHERE product_id=%s
    """, (
        data['product_name'], data['unit'], data['price'],
        data['stock_quantity'], data['discount_percent'], data['description'],
        data['category_id'], data['manufacturer_id'], data['supplier_id'],
        data['photo_file'], product_id
    ))
    conn.commit()


def delete_product(product_id):
    conn = connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE product_id=%s", (product_id,))
    conn.commit()


def sort_manager( search, supplier, sort_text):
    conn = connection()
    cur = conn.cursor()
    if sort_text == "Увелич":
        sql = "ORDER BY products.stock_quantity ASC"
    elif sort_text == "Уменьш":
        sql = "ORDER BY products.stock_quantity DESC"
    else:
        sql = ""
    if supplier == "Все поставщики":
        cur.execute("""SELECT products.*, suppliers.*, manufacturers.*, categories.*
                    FROM products
                    JOIN suppliers ON suppliers.supplier_id = products.supplier_id
                    JOIN manufacturers on manufacturers.manufacturer_id = products.manufacturer_id
                    JOIN categories on categories.category_id = products.category_id
                    WHERE products.product_name LIKE %s OR products.description LIKE %s OR suppliers.supplier_name LIKE %s OR manufacturers.manufacturer_name LIKE %s OR  categories.category_name LIKE %s
                    """ + sql, (f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%"))
    else:
        cur.execute("""SELECT products.*, suppliers.*, manufacturers.*, categories.*
                        FROM products
                        JOIN suppliers ON suppliers.supplier_id = products.supplier_id
                        JOIN manufacturers on manufacturers.manufacturer_id = products.manufacturer_id
                        JOIN categories on categories.category_id = products.category_id
                        WHERE (products.product_name LIKE %s OR products.description LIKE %s OR suppliers.supplier_name LIKE %s OR manufacturers.manufacturer_name LIKE %s OR  categories.category_name LIKE %s) AND supplier_name = %s
                        """ + sql, (f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%", supplier))

    products = cur.fetchall()
    return products