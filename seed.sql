-- seed.sql
-- داده‌های نمونه برای تست پروژه

-- پاک‌سازی داده‌های قبلی (اگه فایل چند بار اجرا بشه)
TRUNCATE customers, products, orders, order_items RESTART IDENTITY CASCADE;

INSERT INTO customers (name, email, city) VALUES
    ('Sara Ahmadi', 'sara@example.com', 'Berlin'),
    ('Hamid Rezaei', 'hamid@example.com', 'Berlin'),
    ('Ali Mohammadi', 'ali@example.com', 'Munich'),
    ('Maryam Hosseini', 'maryam@example.com', 'Hamburg'),
    ('Reza Karimi', 'reza@example.com', 'Tehran');

INSERT INTO products (name, price) VALUES
    ('Laptop', 1200.00),
    ('Mouse', 25.50),
    ('Keyboard', 45.00),
    ('Monitor', 300.00),
    ('Headphones', 80.00);

INSERT INTO orders (customer_id, order_date) VALUES
    (1, '2024-04-01'),
    (1, '2024-05-15'),
    (2, '2024-06-10'),
    (3, '2024-07-20'),
    (4, '2024-08-05');

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 1, 1200.00),
    (1, 2, 2, 25.50),
    (2, 3, 1, 45.00),
    (3, 4, 1, 300.00),
    (4, 5, 1, 80.00),
    (5, 2, 3, 25.50);