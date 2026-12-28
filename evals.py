import time
from decimal import Decimal

from agent import agent
from ask import run_sql

ITEMS = """order_items oi
           JOIN orders o ON o.id = oi.order_id
           JOIN products p ON p.id = oi.product_id
           WHERE o.status = 'completed'"""

CASES = [
    ("How many customers are there?",
     "SELECT COUNT(*) FROM customers"),
    ("Show each city and its number of customers.",
     "SELECT city, COUNT(*) FROM customers GROUP BY city"),
    ("List only the names of Electronics products.",
     "SELECT name FROM products WHERE category = 'Electronics'"),
    ("How many orders were cancelled?",
     "SELECT COUNT(*) FROM orders WHERE status = 'cancelled'"),
    ("What is the total revenue? Return one number.",
     f"SELECT SUM(oi.quantity * oi.unit_price) FROM {ITEMS}"),
    ("Show each product category and its revenue.",
     f"SELECT p.category, SUM(oi.quantity * oi.unit_price) FROM {ITEMS} GROUP BY p.category"),
    ("Show the names and revenue of the top 3 products by revenue.",
     f"SELECT p.name, SUM(oi.quantity * oi.unit_price) AS r FROM {ITEMS} GROUP BY p.name ORDER BY r DESC LIMIT 3"),
    ("Which product sold the most units in completed orders? Return only its name.",
     f"SELECT p.name FROM {ITEMS} GROUP BY p.name ORDER BY SUM(oi.quantity) DESC LIMIT 1"),
    ("How many customers have never placed any order?",
     "SELECT COUNT(*) FROM customers c WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id)"),
    ("What is the average value of a completed order? Return one number.",
     f"SELECT AVG(total) FROM (SELECT SUM(oi.quantity * oi.unit_price) AS total FROM {ITEMS} GROUP BY o.id) t"),
]

def normalize(rows):
    def clean(v):
        if isinstance(v, (int, float, Decimal)):
            v = round(float(v), 2)
        return str(v)
    # ignore row order and column order
    return sorted(tuple(sorted(clean(v) for v in row)) for row in rows)

passed = 0
for question, gold_sql in CASES:
    expected = run_sql(gold_sql)[1]
    try:
        result = agent.invoke({"question": question})
        ok = not result["error"] and normalize(result["rows"]) == normalize(expected)
    except Exception as e:
        result, ok = {}, False
        print("Error:", e)
    passed += ok
    print("PASS" if ok else "FAIL", "-", question)
    if not ok:
        print(result.get("sql"))
    time.sleep(15)  # helps stay within free-tier limits

print(f"\nScore: {passed}/{len(CASES)}")