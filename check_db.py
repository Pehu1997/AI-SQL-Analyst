import os
import psycopg
from dotenv import load_dotenv

# Reads the .env file, so the password stays out of your code
#load_dotenv()
#url = os.environ["DATABASE_URL"]
from pathlib import Path
from dotenv import dotenv_values

env_path = Path(__file__).parent / ".env"
print("Looking for:", env_path)
print("File exists:", env_path.exists())
print("Keys found:", list(dotenv_values(env_path).keys()))

load_dotenv(env_path, override=True, encoding="utf-8-sig")
url = os.environ["DATABASE_URL"]
# TODO: write your SQL here
# Show the top 5 products by revenue (product name, revenue)
# Tables: products, order_items, orders
# Revenue = SUM(quantity * unit_price), only status = 'completed'
query = """
SELECT p.name,
       SUM(oi.quantity * oi.unit_price) AS revenue
FROM order_items oi
JOIN orders o   ON o.id = oi.order_id
JOIN products p ON p.id = oi.product_id
WHERE o.status = 'completed'
GROUP BY p.id, p.name
ORDER BY revenue DESC
LIMIT 5;
"""

# Test 1: reading should work
with psycopg.connect(url) as conn:
    rows = conn.execute(query).fetchall()
    for name, revenue in rows:
        print(name, revenue)

# Test 2: deleting should fail
try:
    with psycopg.connect(url) as conn:
        conn.execute("DELETE FROM orders")
    print("PROBLEM: delete worked!")
except psycopg.errors.InsufficientPrivilege:
    print("Good: delete was blocked")