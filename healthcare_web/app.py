from flask import Flask, render_template, jsonify, request
import psycopg2
from psycopg2.extras import RealDictCursor
from db_config import DB_CONFIG
from datetime import date

app = Flask(__name__)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)


# ==========================================
# COMMON TABLE JOINS
# ==========================================

BASE_QUERY = """
    FROM etl_fact_er_visit f
    JOIN etl_dim_department d
        ON f.department_id = d.department_id
    JOIN etl_dim_demographics g
        ON f.demographics_id = g.demographics_id
    JOIN etl_dim_datetime t
        ON f.datetime_id = t.datetime_id
"""


# ==========================================
# INTERACTIVE FILTERS
# ==========================================

def get_filters():
    conditions = []
    params = []

    department = request.args.get("department")
    gender = request.args.get("gender")
    age_group = request.args.get("age_group")
    visit_date = request.args.get("visit_date")

    if department:
        conditions.append("d.department_referral = %s")
        params.append(department)

    if gender:
        conditions.append("g.gender = %s")
        params.append(gender)

    age_ranges = {
        "0-18": (0, 18),
        "19-35": (19, 35),
        "36-50": (36, 50),
        "51-65": (51, 65)
    }

    if age_group in age_ranges:
        conditions.append("g.age BETWEEN %s AND %s")
        params.extend(age_ranges[age_group])

    elif age_group == "66+":
        conditions.append("g.age >= %s")
        params.append(66)

    if visit_date:
        try:
            selected_date = date.fromisoformat(visit_date)
        except ValueError:
            raise ValueError("Invalid visit date")

        conditions.append(
            "CAST(t.admission_datetime AS DATE) = %s"
        )
        params.append(selected_date)

    return conditions, params


# ==========================================
# COMMON QUERY EXECUTION
# ==========================================

def execute_query(
    select_query,
    group_order="",
    extra_conditions=None,
    single=False,
    apply_filters=True
):
    try:
        if apply_filters:
            conditions, params = get_filters()
        else:
            conditions, params = [], []

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if extra_conditions:
        conditions.extend(extra_conditions)

    where_clause = ""

    if conditions:
        where_clause = " WHERE " + " AND ".join(conditions)

    query = (
        select_query
        + BASE_QUERY
        + where_clause
        + group_order
    )

    conn = get_db_connection()

    try:
        with conn.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute(query, params)

            if single:
                results = cursor.fetchone()
            else:
                results = cursor.fetchall()

        return jsonify(results)

    finally:
        conn.close()


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# API 1: SUMMARY CARDS
# ==========================================

@app.route("/api/summary")
def summary():

    return execute_query(
        """
        SELECT
            COUNT(*) AS total_visits,
            ROUND(AVG(f.wait_time), 2) AS avg_wait_time,
            COUNT(*) FILTER (
                WHERE f.admission_flag = TRUE
            ) AS total_admissions,
            ROUND(
                AVG(f.satisfaction_score), 2
            ) AS avg_satisfaction
        """,
        single=True
    )


# ==========================================
# API 2: DEPARTMENT DISTRIBUTION
# ==========================================

@app.route("/api/departments")
def departments():

    return execute_query(
        """
        SELECT
            d.department_referral AS department,
            COUNT(*) AS total_visits
        """,
        """
        GROUP BY d.department_referral
        ORDER BY total_visits DESC
        """
    )


# ==========================================
# API 3: GENDER DISTRIBUTION
# ==========================================

@app.route("/api/gender")
def gender():

    return execute_query(
        """
        SELECT
            g.gender,
            COUNT(*) AS total_visits
        """,
        """
        GROUP BY g.gender
        ORDER BY total_visits DESC
        """
    )


# ==========================================
# API 4: AGE GROUP DISTRIBUTION
# ==========================================

@app.route("/api/age-groups")
def age_groups():

    return execute_query(
        """
        SELECT
            CASE
                WHEN g.age <= 18 THEN '0-18'
                WHEN g.age <= 35 THEN '19-35'
                WHEN g.age <= 50 THEN '36-50'
                WHEN g.age <= 65 THEN '51-65'
                ELSE '66+'
            END AS age_group,
            COUNT(*) AS total_visits
        """,
        """
        GROUP BY age_group
        ORDER BY age_group
        """
    )


# ==========================================
# API 5: PATIENT ADMISSION STATUS
# ==========================================

@app.route("/api/admission-status")
def admission_status():

    return execute_query(
        """
        SELECT
            CASE
                WHEN f.admission_flag = TRUE
                    THEN 'Admitted'
                WHEN f.admission_flag = FALSE
                    THEN 'Not Admitted'
                ELSE 'Unknown'
            END AS admission_status,
            COUNT(*) AS total_visits
        """,
        """
        GROUP BY admission_status
        ORDER BY admission_status
        """
    )


# ==========================================
# API 6: AVERAGE WAITING TIME
# ==========================================

@app.route("/api/waiting-time")
def waiting_time():

    return execute_query(
        """
        SELECT
            d.department_referral AS department,
            ROUND(
                AVG(f.wait_time), 2
            ) AS avg_wait_time
        """,
        """
        GROUP BY d.department_referral
        ORDER BY avg_wait_time DESC
        """
    )


# ==========================================
# API 7: PATIENT SATISFACTION
# ==========================================

@app.route("/api/satisfaction")
def satisfaction():

    return execute_query(
        """
        SELECT
            f.satisfaction_score,
            COUNT(*) AS total_visits
        """,
        """
        GROUP BY f.satisfaction_score
        ORDER BY f.satisfaction_score
        """,
        extra_conditions=[
            "f.satisfaction_score IS NOT NULL"
        ]
    )


# ==========================================
# API 8: DEPARTMENT FILTER OPTIONS
# ==========================================

@app.route("/api/filter-options")
def filter_options():

    return execute_query(
        """
        SELECT DISTINCT
            d.department_referral AS department
        """,
        """
        ORDER BY department
        """,
        apply_filters=False
    )


# ==========================================
# START FLASK APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)