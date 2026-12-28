INSERT INTO customers (name, city, signup_date)
SELECT 'Customer ' || g,
       (ARRAY['Bengaluru','Mumbai','Delhi','Chennai','Pune'])[1 + floor(random()*5)::int],
       DATE '2025-01-01' + floor(random()*365)::int
FROM generate_series(1,200) g;

INSERT INTO products (name, category, price) VALUES
('Wireless Mouse','Electronics',799), ('Keyboard','Electronics',1499),
('Headphones','Electronics',2499), ('Water Bottle','Home',399),
('Desk Lamp','Home',999), ('Notebook','Stationery',99),
('Pen Set','Stationery',199), ('Backpack','Accessories',1799);

INSERT INTO orders (customer_id, order_date, status)
SELECT 1 + floor(random()*200)::int,
       DATE '2026-01-01' + floor(random()*360)::int,
       CASE WHEN random() < 0.9 THEN 'completed' ELSE 'cancelled' END
FROM generate_series(1,2000);

INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT o.id, p.id, 1 + floor(random()*3)::int, p.price
FROM orders o
CROSS JOIN LATERAL (
  SELECT id, price FROM products
  ORDER BY random() + o.id * 0
  LIMIT 1 + (o.id % 3)
) p;