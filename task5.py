import mysql.connector


# =========================
# CONNECTION
# =========================
def create_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            database="employee"
        )
        print("✅ Connected successfully")
        return conn
    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
        return None


# =========================
# 1. AVERAGE EMPLOYMENT DURATION (OVERALL)
# =========================
def avg_employment_duration(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            AVG(DATEDIFF(to_date, from_date)) AS avg_duration_days
        FROM dept_emp;
    """

    cursor.execute(query)
    result = cursor.fetchone()[0]

    print(f"\n📊 Average employment duration (days): {round(result, 2)}")

    cursor.close()


# =========================
# 2. DEPARTMENTS WITH HIGHEST / LOWEST RETENTION
# =========================
def department_retention(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            d.dept_name,
            AVG(DATEDIFF(de.to_date, de.from_date)) AS avg_tenure
        FROM dept_emp de
        JOIN department d ON de.dept_no = d.dept_no
        GROUP BY d.dept_name
        ORDER BY avg_tenure DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n🏢 Department Retention (High → Low):")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 3. FACTORS CORRELATED WITH LONG TENURE
# =========================
def tenure_factors(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            e.gender,
            t.title,
            AVG(DATEDIFF(de.to_date, de.from_date)) AS avg_tenure
        FROM employee e
        JOIN dept_emp de ON e.emp_no = de.emp_no
        JOIN title t ON e.emp_no = t.emp_no
        GROUP BY e.gender, t.title
        ORDER BY avg_tenure DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n📈 Factors correlated with long tenure (Gender + Title):")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 4. LEFT vs STAYED ANALYSIS
# =========================
def left_vs_stayed(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            CASE 
                WHEN to_date = '9999-01-01' THEN 'STAYED'
                ELSE 'LEFT'
            END AS status,
            AVG(DATEDIFF(to_date, from_date)) AS avg_duration
        FROM dept_emp
        GROUP BY status;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n👥 Left vs Stayed Employees:")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 5. RETENTION RISK SCORING (CURRENT EMPLOYEES)
# =========================
def retention_risk_scoring(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            e.emp_no,
            e.first_name,
            e.last_name,
            d.dept_name,
            DATEDIFF(CURDATE(), de.from_date) AS tenure_days,
            CASE 
                WHEN DATEDIFF(CURDATE(), de.from_date) < 365 THEN 'HIGH RISK'
                WHEN DATEDIFF(CURDATE(), de.from_date) BETWEEN 365 AND 1825 THEN 'MEDIUM RISK'
                ELSE 'LOW RISK'
            END AS retention_risk
        FROM employee e
        JOIN current_dept_emp de ON e.emp_no = de.emp_no
        JOIN department d ON de.dept_no = d.dept_no;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n⚠️ Retention Risk Scoring:")
    for row in rows[:15]:
        print(row)

    cursor.close()


# =========================
# MAIN
# =========================
def main():
    conn = create_connection()
    if conn is None:
        return

    avg_employment_duration(conn)
    department_retention(conn)
    tenure_factors(conn)
    left_vs_stayed(conn)
    retention_risk_scoring(conn)

    conn.close()
    print("\n🔚 Retention analysis completed")


if __name__ == "__main__":
    main()