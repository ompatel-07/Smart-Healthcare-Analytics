
import pandas as pd
import psycopg2
from pathlib import Path

# ==========================================
# STEP 1: DATABASE CONFIGURATION
# ==========================================

DB_CONFIG = {
    "host": "localhost",
    "database": "smart_healthcare",
    "user": "postgres",
    "password": "YOURPASSWORD",
    "port": 5432
}

# Replace YOUR_PASSWORD with your PostgreSQL password.
# Do not share your password in screenshots or messages.

# ==========================================
# STEP 2: LOAD TRANSFORMED DATASET
# ==========================================

file_path = Path("dataset") / "Hospital_ER_Transformed.csv"

print("Loading transformed healthcare dataset...")

df = pd.read_csv(file_path)

# Convert missing satisfaction scores to None
df["satisfaction_score"] = df["satisfaction_score"].where(
    df["satisfaction_score"].notna(), None
)

# Convert admission datetime values
df["admission_datetime"] = pd.to_datetime(
    df["admission_datetime"]
)

print("Records loaded from CSV:", len(df))

# ==========================================
# STEP 3: CONNECT TO POSTGRESQL
# ==========================================

connection = None
cursor = None

try:
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()

    print("\nSuccessfully connected to PostgreSQL!")

    # ======================================
    # STEP 4: CREATE STAGING TABLE
    # ======================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stg_er_visits (
            staging_id BIGSERIAL PRIMARY KEY,
            admission_datetime TIMESTAMP NOT NULL,
            gender VARCHAR(20),
            age INTEGER,
            race VARCHAR(100),
            department_referral VARCHAR(100),
            admission_flag BOOLEAN,
            satisfaction_score NUMERIC(5,2),
            wait_time INTEGER
        );
    """)

    connection.commit()

    print("Staging table created or already exists.")

    # ======================================
    # STEP 5: LOAD DATA INTO POSTGRESQL
    # ======================================

    # Prevent accidental duplicate loading:
    # replace existing staging contents with this CSV.
    cursor.execute("TRUNCATE TABLE stg_er_visits RESTART IDENTITY;")

    insert_query = """
        INSERT INTO stg_er_visits (
            admission_datetime,
            gender,
            age,
            race,
            department_referral,
            admission_flag,
            satisfaction_score,
            wait_time
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
    """

    records = []

    for row in df.itertuples(index=False, name=None):
        records.append(tuple(
            None if pd.isna(value) else value
            for value in row
        ))

    cursor.executemany(insert_query, records)

    connection.commit()

    print("Healthcare records loaded successfully!")

    # ======================================
    # STEP 6: VERIFY LOADED RECORDS
    # ======================================

    cursor.execute("""
        SELECT COUNT(*)
        FROM stg_er_visits;
    """)

    total_records = cursor.fetchone()[0]

    print("\n========== POSTGRESQL VERIFICATION ==========")
    print("Total records in staging table:", total_records)

    cursor.execute("""
        SELECT
            admission_datetime,
            gender,
            age,
            department_referral,
            admission_flag,
            satisfaction_score,
            wait_time
        FROM stg_er_visits
        ORDER BY staging_id
        LIMIT 5;
    """)

    print("\nFirst 5 records in PostgreSQL:")

    for record in cursor.fetchall():
        print(record)

    print("\nETL loading process completed successfully!")

except Exception as error:
    if connection:
        connection.rollback()

    print("\nError during PostgreSQL loading:", error)

finally:
    if cursor:
        cursor.close()

    if connection:
        connection.close()

    print("\nDatabase connection closed.")
