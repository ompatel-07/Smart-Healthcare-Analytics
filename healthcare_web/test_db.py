import psycopg2
from db_config import DB_CONFIG

try:
    conn = psycopg2.connect(**DB_CONFIG)

    print("Database connected successfully!")

    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT COUNT(*)
            FROM etl_fact_er_visit;
        """)

        total_records = cursor.fetchone()[0]
        print("Total healthcare records:", total_records)

    conn.close()

except Exception as e:
    print("Database connection error:", e)