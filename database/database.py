import pymysql
from pymysql import cursors


class Database:
    def __init__(self):
        self.connection=pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='demo',
            cursorclass=pymysql.cursors.DictCursor
        )

    def check_auth(self, log, passw):
        with self.connection.cursor() as cursor:
            sql="SELECT * FROM users WHERE login=%s AND password=%s"
            cursor.execute(sql, (log, passw))
            return cursor.fetchone()

    # id_pr | name | description | category_id | supplier_id | manufacturer_id | price | quantity | discount | img
    def get_products(self):
        with self.connection.cursor() as cursor:
            sql = """
            SELECT products.id_pr,
            products.name AS pr_name,
            products.description,
            products.price,
            products.quantity,
            products.discount,
            products.img,
            categories.name AS cat_name,
            manufacturers.name AS man_name,
            suppliers.name AS sup_name
            FROM products 
            JOIN categories ON products.category_id = categories.id_cat
            JOIN manufacturers ON products.manufacturer_id = manufacturers.id_man
            JOIN suppliers ON products.supplier_id = suppliers.id_supl
            """
            cursor.execute(sql)
            return cursor.fetchall()

    def add_product(self, name, descr, categ, supp, man, price, quant, disc, image):
        with self.connection.cursor() as cursor:
            sql = """
            INSERT INTO products(name, description, category_id, supplier_id, manufacturer_id, price, quantity, discount, img)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (name, descr, categ, supp, man, price, quant, disc, image))
            self.connection.commit()
            return True


    def update_product(self, id_pr, name, description, category_id, supplier_id, manufacturer_id, price, quantity, discount, img):
        with self.connection.cursor() as cursor:
            sql = """
            UPDATE products 
            SET name=%s, description=%s, category_id=%s, supplier_id=%s, 
                manufacturer_id=%s, price=%s, quantity=%s, discount=%s, img=%s
            WHERE id_pr=%s
            """
            cursor.execute(sql, (name, description, category_id, supplier_id, manufacturer_id, price, quantity, discount, img, id_pr))
            self.connection.commit()
            return True


    def delete_product(self, get_id):
        with self.connection.cursor() as cursor:
            sql="DELETE FROM products WHERE id_pr=%s"
            cursor.execute(sql, (get_id))
            self.connection.commit()
            return True


    def get_orders(self):
        with self.connection.cursor() as cursor:
            self.connection.commit()
            sql="""
            SELECT orders.id_ord,
            orders.article,
            users.full_name,
            pickup_points.address,
            orders.order_date,
            orders.delivery_date,
            statuses.name AS stat_name
            FROM orders
            JOIN users ON orders.client_id=users.id_user
            JOIN pickup_points ON orders.address_pick=pickup_points.id_pick
            JOIN statuses ON orders.status_id=statuses.id_stat
            ORDER BY orders.order_date DESC
            """
            cursor.execute(sql)
            return cursor.fetchall()

    def update_order(self, order_id, status_id, address_pick, delivery_date):
        with self.connection.cursor() as cursor:
            sql = "UPDATE orders SET status_id=%s, address_pick=%s, delivery_date=%s WHERE id_ord=%s"
            cursor.execute(sql, (status_id, address_pick, delivery_date, order_id))
            self.connection.commit()
            return True


    def delete_order(self, order_id):
        with self.connection.cursor() as cursor:

            sql_items = "DELETE FROM order_items WHERE order_id=%s"
            cursor.execute(sql_items, (order_id,))

            sql_order="DELETE FROM orders WHERE id_ord=%s"
            cursor.execute(sql_order, (order_id,))

            self.connection.commit()
            return True


    # ---------------------------------МЕТОДЫ ДЛЯ ЗАКАЗОВ---------------------------------

    def get_pickup_points(self):
        with self.connection.cursor() as cursor:
            cursor.execute("SELECT * FROM pickup_points")
            return cursor.fetchall()

    def get_statuses(self):
        with self.connection.cursor() as cursor:
            cursor.execute("SELECT * FROM statuses")
            return cursor.fetchall()

    def get_next_article(self):
        with self.connection.cursor() as cursor:
            cursor.execute("SELECT MAX(article) as max_article FROM orders")
            result = cursor.fetchone()
            max_art = result['max_article'] if result['max_article'] else 1000
            return max_art + 1

    def create_order(self, order_data, items):
        # id_ord | client_id | article | status_id | address_pick | order_date | delivery_date | overall_price
        with self.connection.cursor() as cursor:
            cursor_order="""
            INSERT INTO orders (client_id, article, status_id, address_pick, order_date, delivery_date, overall_price)
            VALUES (%s, %s, %s, %s, NOW(), %s, %s)"""
            cursor.execute(cursor_order, (
                order_data['client_id'],
                order_data['article'],
                order_data['status_id'],
                order_data['address_pick'],
                order_data['delivery_data'],
                order_data['overall_price']
            ))
            last_id=cursor.lastrowid
            sql_item = "INSERT INTO order_items (order_id, product_id, quantity) VALUES (%s, %s, %s)"
            for item in items:
                cursor.execute(sql_item, (last_id, item['product_id'], item['quantity']))

                cursor_update="""UPDATE products 
                                SET quantity=quantity-%s 
                                WHERE id_pr = %s"""
                cursor.execute(cursor_update, (item['quantity'], item['product_id']))

            self.connection.commit()
            return last_id



    def get_categories(self):
        with self.connection.cursor() as cursor:
            sql="SELECT * FROM categories"
            cursor.execute(sql)
            return cursor.fetchall()

    def get_suppliers(self):
        with self.connection.cursor() as cursor:
            sql = "SELECT * FROM suppliers"
            cursor.execute(sql)
            return cursor.fetchall()

    def get_manu(self):
        with self.connection.cursor() as cursor:
            sql="SELECT * FROM manufacturers"
            cursor.execute(sql)
            return cursor.fetchall()
