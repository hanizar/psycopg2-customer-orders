# psycopg2-customer-orders

مینی‌پروژه‌ی تمرینی برای کار با PostgreSQL از طریق psycopg2 در پایتون.

## قابلیت‌ها
- CRUD مشتری (ایجاد، خواندن، به‌روزرسانی، حذف)
- جستجوی پویا بر اساس شهر و/یا نام
- دریافت سفارش‌های مشتری همراه با نام محصول و مجموع مبلغ
- مشتریان برتر بر اساس مجموع خرید
- آمار فروش محصولات (تعداد و درآمد)
- سفارش‌های بین دو تاریخ
- تعداد کل مشتریان

## پیش‌نیازها
- Python 3.8+
- PostgreSQL 12+ (یا Docker)

## راه‌اندازی

### ۰. ورود به پوشه‌ی پروژه
```bash
cd psycopg2-customer-orders
```

### ۱. نصب وابستگی‌ها
```bash
pip install -r requirements.txt
```

### ۲. تنظیم متغیرهای محیطی
```bash
cp .env.example .env
```
سپس فایل `.env` را باز کرده و مقادیر را ویرایش کنید (مخصوصاً `DB_PASSWORD`).

> کد با `python-dotenv` فایل `.env` را به‌صورت خودکار می‌خواند.

### ۳. بالا آوردن دیتابیس

**روش الف: Postgres محلی**
```bash
createdb orders
psql -d orders -f schema.sql
psql -d orders -f seed.sql
```

**روش ب: Docker**
```bash
docker compose up -d
```
Docker به‌طور خودکار `schema.sql` و `seed.sql` را اجرا می‌کند.
(رمز پیش‌فرض در `docker-compose.yml` برابر `postgres` است.)

برای خاموش کردن Docker:
```bash
docker compose down
```

برای اجرای مجدد `schema.sql` و `seed.sql` (پاک کردن volume):
```bash
docker compose down -v
docker compose up -d
```

### ۴. اجرا
```bash
python main.py
```

## متغیرهای محیطی

| متغیر | پیش‌فرض | توضیح |
|---|---|---|
| `DB_HOST` | `localhost` | آدرس دیتابیس |
| `DB_NAME` | `orders` | نام دیتابیس |
| `DB_USER` | `postgres` | نام کاربری |
| `DB_PASSWORD` | (الزامی) | رمز عبور |

## ساختار پروژه
- `customer_orders.py` — توابع دیتابیس
- `main.py` — مثال‌های اجرا
- `schema.sql` — ساخت جداول
- `seed.sql` — داده‌های نمونه
- `requirements.txt` — وابستگی‌ها
- `.env.example` — نمونه‌ی متغیرهای محیطی
- `.gitignore` — فایل‌های نادیده‌گرفته‌شده
- `docker-compose.yml` — راه‌اندازی سریع با Docker

## مثال استفاده

```python
from customer_orders import get_all_customers, add_customer

# نمایش همه مشتریان
for c in get_all_customers():
    print(c)

# اضافه کردن مشتری جدید
new_id = add_customer("New User", "newuser@example.com", "Tehran")
print(f"New customer id: {new_id}")
```

## توابع موجود

| تابع | توضیح |
|---|---|
| `get_all_customers()` | همه‌ی مشتریان |
| `get_customer_by_email(email)` | جستجو با ایمیل |
| `add_customer(name, email, city)` | افزودن مشتری |
| `get_customer_orders(customer_id)` | سفارش‌های مشتری |
| `update_customer_city(customer_id, new_city)` | به‌روزرسانی شهر |
| `delete_customer(customer_id)` | حذف مشتری |
| `get_top_customers(limit=3)` | مشتریان برتر |
| `search_customers(city=None, name=None)` | جستجوی پویا |
| `get_customer_count()` | تعداد مشتریان |
| `get_orders_by_date_range(start, end)` | سفارش‌های بازه‌ی زمانی |
| `get_product_sales()` | فروش محصولات |
| `get_all_product_sales()` | فروش همه‌ی محصولات (شامل بدون فروش) |

## لایسنس
MIT