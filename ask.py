import os
from datetime import date
from pathlib import Path

import psycopg
import sqlglot
from sqlglot import exp
from dotenv import load_dotenv
from google import genai

load_dotenv(Path(__file__).parent / ".env", encoding="utf-8-sig")
DB_URL = os.environ["DATABASE_URL"]
client = genai.Client()  # reads GEMINI_API_KEY

def get_schema():
    with psycopg.connect(DB_URL) as conn:
        columns = conn.execute("""
            SELECT table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position
        """).fetchall()
        keys = conn.execute("""
            SELECT conrelid::regclass::text, pg_get_constraintdef(oid)
            FROM pg_constraint
            WHERE connamespace = 'public'::regnamespace
              AND contype IN ('f', 'c')
        """).fetchall()
    lines = [f"{t}.{c} ({d})" for t, c, d in columns]
    lines += [f"{t}: {rule}" for t, rule in keys]
    return "\n".join(lines)

def generate_sql(question):
    prompt = f"""You write PostgreSQL queries.
Schema:
{get_schema()}

Today is {date.today()}. Revenue means quantity * unit_price
on completed orders.
Return only one SELECT query, with no explanation.

Question: {question}"""
    response = client.models.generate_content(
        model="gemini-3.8-flash", contents=prompt
    )
    sql = response.text.strip()
    return sql.removeprefix("```sql").removeprefix("```").removesuffix("```").strip()

def run_sql(sql):
    statements = sqlglot.parse(sql, read="postgres")
    if len(statements) != 1 or not isinstance(statements[0], exp.Query):
        raise ValueError("Only a single SELECT query is allowed")
    with psycopg.connect(DB_URL) as conn:
        conn.read_only = True
        cursor = conn.execute(sql)
        headers = [col.name for col in cursor.description]
        return headers, cursor.fetchmany(100)

if __name__ == "__main__":
    question = input("Ask a question: ")
    sql = generate_sql(question)
    print("\nSQL:\n", sql)
    headers, rows = run_sql(sql)
    print("\n", headers)
    for row in rows:
        print(row)