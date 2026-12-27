import os
import psycopg2
from psycopg2 import Error
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

# تنظیمات اتصال (در صورت نیاز تغییر دهید)
def get_connection():
    password = os.getenv("DB_PASSWORD")
    if password is None:
        raise RuntimeError("DB_PASSWORD environment variable is not set")
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "orders"),
        user=os.getenv("DB_USER", "postgres"),
        password=password,
    )

# 1. چاپ همه مشتریان
def get_all_customers():
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM customers")
            return cur.fetchall()
    except Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        conn.close()
    

# 2. تابع جستجوی مشتری بر اساس ایمیل
def get_customer_by_email(email):
    """
    یک مشتری را بر اساس ایمیل برمی‌گرداند.
    اگر پیدا نشود None برمی‌گرداند.
    """
    conn = get_connection()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM customers WHERE email = %s", (email,))
            return cur.fetchone() # اگر پیدا نشود None برمی‌گرداند
    except Error as e:
        print(f"Database error: {e}")
        return None
    finally:
        conn.close()

# 3. تابع اضافه کردن مشتری  
def add_customer(name, email, city):
    """
    یک مشتری جدید اضافه می‌کند و id او را برمی‌گرداند.
    """
    conn = get_connection()
    
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # RETURNING id لازم است چون INSERT به‌تنهایی رکورد برنمی‌گرداند.
            # بدون RETURNING، fetchone() خطا می‌دهد.
            cur.execute(
                "INSERT INTO customers (name, email, city) VALUES (%s, %s, %s) RETURNING id", 
                (name, email, city)
            )
            new_id = cur.fetchone()["id"]   # چون RealDictCursor است
            conn.commit()
            return new_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# 4. تابع دریافت سفارش‌های مشتری (با نام محصول و مجموع مبلغ)   
def get_customer_orders(customer_id):
    """
    همه سفارش‌های یک مشتری را همراه با نام محصول و مجموع مبلغ برمی‌گرداند.
    فرض بر این است که جداول زیر وجود دارند:
    - orders (id, customer_id, order_date)
    - order_items (order_id, product_id, quantity, unit_price)
    - products (id, name, price)
    """
    
    conn = get_connection()
    
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT
                    o.id AS order_id,
                    p.name AS product,
                    oi.quantity,
                    oi.unit_price,
                    oi.unit_price * oi.quantity AS total
                FROM orders o
                JOIN order_items oi ON oi.order_id = o.id
                JOIN products p ON oi.product_id = p.id
                WHERE o.customer_id = %s
                ORDER BY o.id
                """,
                (customer_id,)
            )
            return cur.fetchall()
    except Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        conn.close()
        
# 5. تابع به‌روزرسانی شهر مشتری
def update_customer_city(customer_id, new_city):
    """
    شهر مشتری را به‌روزرسانی می‌کند.
    """
    conn = get_connection()
    
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "UPDATE customers SET city = %s WHERE id = %s",
                (new_city, customer_id)
            )
            conn.commit()
            return cur.rowcount > 0   # True اگر رکوردی به‌روز شد
    except Error as e:
        conn.rollback()
        print(f"Database error: {e}")
        return False
    finally:
        conn.close()
 
# 6. حذف مشتری     
def delete_customer(customer_id):
    """
    مشتری را بر اساس id حذف می‌کند.
    در صورت موفقیت True و در غیر این صورت False برمی‌گرداند.
    """
    
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM customers WHERE id = %s", (customer_id,))
            conn.commit()
            return cur.rowcount > 0
    except Error as e:
        conn.rollback()
        print(f"Database error: {e}")
        return False
    finally:
        conn.close()
        
#7. مشتریان برتر بر اساس مجموع خرید
def get_top_customers(limit=3):
    """
    مشتریان برتر را بر اساس مجموع مبلغ خرید برمی‌گرداند.
    """
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT c.id, c.name, SUM(oi.unit_price * oi.quantity) AS total_spent
                FROM customers c
                JOIN orders o ON c.id = o.customer_id
                JOIN order_items oi ON oi.order_id = o.id
                GROUP BY c.id, c.name
                ORDER BY total_spent DESC
                LIMIT %s
                """, (limit,))
            return cur.fetchall()
    except Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        conn.close()
        
#8. جستجوی پویا بر اساس شهر یا نام (یا هر دو)
def search_customers(city=None, name=None):
    """
    مشتریان را بر اساس شهر و/یا نام جستجو می‌کند.
    کوئری به صورت پویا ساخته می‌شود.
    """
    
    conn = get_connection()   
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # ساخت شرط‌ها و پارامترها به صورت پویا
            conditions = []
            params = []

            if city is not None:
                conditions.append("city = %s")
                params.append(city)

            if name is not None:
                conditions.append("name ILIKE %s")   # ILIKE = case-insensitive
                params.append(f"%{name}%")            # جستجوی جزئی

            # ساخت کوئری نهایی
            query = "SELECT * FROM customers"
            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            cur.execute(query, tuple(params))
            return cur.fetchall()
    except Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        conn.close()
        
# 9. تعداد کل مشتریان
def get_customer_count():
    """
    تعداد کل مشتریان را برمی‌گرداند.
    """
    
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM customers")
            return cur.fetchone()[0]
    except Error as e:
        print(f"Database error: {e}")
        return 0
    finally:
        conn.close()

# 10. سفارش‌های بین دو تاریخ
def get_orders_by_date_range(start_date, end_date):
    """
    سفارش‌های بین دو تاریخ را برمی‌گرداند.
    تاریخ‌ها باید به صورت رشته با فرمت 'YYYY-MM-DD' یا شیء date باشند.
    """
    
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT * FROM orders
                WHERE order_date BETWEEN %s AND %s
                ORDER BY order_date
                """,
                (start_date, end_date)
            )
            return cur.fetchall()
    except Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        conn.close()

# 11. فروش هر محصول (تعداد فروش + مجموع درآمد)
def get_product_sales():
    """
    برای هر محصول، تعداد فروش و مجموع درآمد را برمی‌گرداند.
    """
    
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT p.id, p.name,
                    SUM(oi.quantity) AS total_sold,
                    SUM(oi.unit_price * oi.quantity) AS total_revenue
                FROM products p
                JOIN order_items oi ON p.id = oi.product_id
                GROUP BY p.id, p.name
                ORDER BY total_sold DESC
                """)
            return cur.fetchall()
    except Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        conn.close()
    
# 12. نسخه پیشرفته (شامل محصولات بدون فروش)
def get_all_product_sales():
    """
    برای همه محصولات (شامل آن‌هایی که فروش نداشته‌اند)،
    تعداد فروش و مجموع درآمد را برمی‌گرداند.
    """
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT p.id, p.name,
                    COALESCE(SUM(oi.quantity), 0) AS total_sold,
                    COALESCE(SUM(oi.unit_price * oi.quantity), 0) AS total_revenue
                FROM products p
                LEFT JOIN order_items oi ON p.id = oi.product_id
                GROUP BY p.id, p.name
                ORDER BY total_sold DESC
                """)
            return cur.fetchall()
    except Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        conn.close()
