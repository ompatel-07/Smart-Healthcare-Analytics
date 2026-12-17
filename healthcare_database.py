
import psycopg2
from psycopg2.extras import RealDictCursor


# --------------------------------------------------
# DATABASE CONNECTION SETTINGS
# --------------------------------------------------

DB_CONFIG = {
    "host": "localhost",
    "database": "smart_healthcare",
    "user": "postgres",
    "password": "YOURPASSWORD",
    "port": 5432
}


# --------------------------------------------------
# FUNCTION 1: CREATE SIX DATABASE TABLES
# --------------------------------------------------

def create_tables():
    connection = None
    cursor = None

    try:
        connection = psycopg2.connect(**DB_CONFIG)
        cursor = connection.cursor()

        # 1. Patient Dimension
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Dim_Patient (
                patient_id VARCHAR(10) PRIMARY KEY,
                patient_name VARCHAR(100),
                gender VARCHAR(10),
                age INTEGER
            );
        """)

        # 2. Date Dimension
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Dim_Date (
                date_id SERIAL PRIMARY KEY,
                visit_date DATE UNIQUE,
                day INTEGER,
                month INTEGER,
                year INTEGER
            );
        """)

        # 3. Time Dimension
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Dim_Time (
                time_id SERIAL PRIMARY KEY,
                visit_time TIME UNIQUE,
                hour INTEGER,
                minute INTEGER
            );
        """)

        # 4. Hospital Dimension
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Dim_Hospital (
                hospital_id VARCHAR(10) PRIMARY KEY,
                hospital_name VARCHAR(100),
                city VARCHAR(50)
            );
        """)

        # 5. Triage Dimension
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Dim_Triage (
                triage_id SERIAL PRIMARY KEY,
                triage_level INTEGER UNIQUE,
                severity VARCHAR(50)
            );
        """)

        # 6. Emergency Department Fact Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Fact_ED_Visit (
                visit_id SERIAL PRIMARY KEY,
                patient_id VARCHAR(10)
                    REFERENCES Dim_Patient(patient_id),
                date_id INTEGER
                    REFERENCES Dim_Date(date_id),
                time_id INTEGER
                    REFERENCES Dim_Time(time_id),
                hospital_id VARCHAR(10)
                    REFERENCES Dim_Hospital(hospital_id),
                triage_id INTEGER
                    REFERENCES Dim_Triage(triage_id),
                wait_time INTEGER,
                treatment_time INTEGER
            );
        """)

        connection.commit()

        print("All six healthcare tables created successfully!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error creating tables:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# --------------------------------------------------
# FUNCTION 2: INSERT SAMPLE HEALTHCARE DATA
# --------------------------------------------------

def insert_sample_data():
    connection = None
    cursor = None

    try:
        connection = psycopg2.connect(**DB_CONFIG)
        cursor = connection.cursor()

        # Insert patients
        cursor.executemany("""
            INSERT INTO Dim_Patient
            (patient_id, patient_name, gender, age)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (patient_id) DO NOTHING;
        """, [
            ("P001", "John Smith", "Male", 35),
            ("P002", "Emily Johnson", "Female", 28),
            ("P003", "Michael Brown", "Male", 45)
        ])

        # Insert dates
        cursor.executemany("""
            INSERT INTO Dim_Date
            (visit_date, day, month, year)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (visit_date) DO NOTHING;
        """, [
            ("2026-10-10", 10, 10, 2026),
            ("2026-10-11", 11, 10, 2026)
        ])

        # Insert times
        cursor.executemany("""
            INSERT INTO Dim_Time
            (visit_time, hour, minute)
            VALUES (%s, %s, %s)
            ON CONFLICT (visit_time) DO NOTHING;
        """, [
            ("09:30", 9, 30),
            ("10:15", 10, 15),
            ("11:00", 11, 0)
        ])

        # Insert hospitals
        cursor.executemany("""
            INSERT INTO Dim_Hospital
            (hospital_id, hospital_name, city)
            VALUES (%s, %s, %s)
            ON CONFLICT (hospital_id) DO NOTHING;
        """, [
            ("H001", "City General Hospital", "Boston"),
            ("H002", "Community Medical Center", "Lowell")
        ])

        # Insert triage levels
        cursor.executemany("""
            INSERT INTO Dim_Triage
            (triage_level, severity)
            VALUES (%s, %s)
            ON CONFLICT (triage_level) DO NOTHING;
        """, [
            (1, "Critical"),
            (2, "Emergency"),
            (3, "Urgent")
        ])

        # Insert emergency department visits
        visits = [
            ("P001", "2026-10-10", "09:30", "H001", 2, 35, 60),
            ("P002", "2026-10-10", "10:15", "H002", 3, 25, 45),
            ("P003", "2026-10-11", "11:00", "H001", 1, 15, 90)
        ]

        for visit in visits:
            cursor.execute("""
                INSERT INTO Fact_ED_Visit
                (patient_id, date_id, time_id, hospital_id,
                 triage_id, wait_time, treatment_time)
                SELECT
                    %s, d.date_id, t.time_id, %s,
                    tr.triage_id, %s, %s
                FROM Dim_Date d
                CROSS JOIN Dim_Time t
                CROSS JOIN Dim_Triage tr
                WHERE d.visit_date = %s
                  AND t.visit_time = %s
                  AND tr.triage_level = %s
                  AND NOT EXISTS (
                      SELECT 1 FROM Fact_ED_Visit f
                      WHERE f.patient_id = %s
                        AND f.date_id = d.date_id
                        AND f.time_id = t.time_id
                        AND f.hospital_id = %s
                  );
            """, (
                visit[0], visit[3], visit[5], visit[6],
                visit[1], visit[2], visit[4],
                visit[0], visit[3]
            ))

        connection.commit()

        print("Sample healthcare data inserted successfully!")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Error inserting data:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# --------------------------------------------------
# FUNCTION 3: RETRIEVE DATA USING REALDICTCURSOR
# --------------------------------------------------

def retrieve_healthcare_data():
    connection = None
    cursor = None

    try:
        connection = psycopg2.connect(**DB_CONFIG)

        # Return database rows as dictionaries
        cursor = connection.cursor(
            cursor_factory=RealDictCursor
        )

        cursor.execute("""
            SELECT
                f.visit_id,
                p.patient_id,
                p.patient_name,
                p.age,
                d.visit_date,
                t.visit_time,
                h.hospital_name,
                tr.severity,
                f.wait_time,
                f.treatment_time
            FROM Fact_ED_Visit f
            JOIN Dim_Patient p
                ON f.patient_id = p.patient_id
            JOIN Dim_Date d
                ON f.date_id = d.date_id
            JOIN Dim_Time t
                ON f.time_id = t.time_id
            JOIN Dim_Hospital h
                ON f.hospital_id = h.hospital_id
            JOIN Dim_Triage tr
                ON f.triage_id = tr.triage_id
            ORDER BY f.visit_id;
        """)

        records = cursor.fetchall()

        print("\nHealthcare Visit Records:")
        print("-" * 60)

        for record in records:
            print(dict(record))

        print("\nTotal records retrieved:", len(records))

    except Exception as error:
        print("Error retrieving data:", error)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()



def update_patient():
    """Update a patient's age in the database."""
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                UPDATE Dim_Patient
                SET age = %s
                WHERE patient_id = %s
                RETURNING patient_id, patient_name, age;
            """, (36, 'P001'))

            updated_record = cursor.fetchone()
            conn.commit()

            print("\nPatient Update Result:")
            print(updated_record)

    except Exception as e:
        conn.rollback()
        print("Error updating patient:", e)

    finally:
        conn.close()



def delete_patient():
    """Delete a patient's visit and patient record safely."""
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        with conn.cursor() as cursor:

            # First delete the related healthcare visit
            cursor.execute("""
                DELETE FROM Fact_ED_Visit
                WHERE patient_id = %s;
            """, ('P003',))

            print("Related healthcare visit deleted.")

            # Then delete the patient
            cursor.execute("""
                DELETE FROM Dim_Patient
                WHERE patient_id = %s
                RETURNING patient_id, patient_name;
            """, ('P003',))

            deleted_record = cursor.fetchone()
            conn.commit()

            print("\nPatient Delete Result:")
            print(deleted_record)

    except Exception as e:
        conn.rollback()
        print("Error deleting patient:", e)

    finally:
        conn.close()



# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":
    create_tables()
    insert_sample_data()
    retrieve_healthcare_data()
    update_patient()
    delete_patient()
