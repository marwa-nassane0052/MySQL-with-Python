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
# 1. SALARY RANGE BY DEPARTMENT
# =========================
def salary_range_by_department(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            d.dept_name,
            MIN(s.amount) AS min_salary,
            MAX(s.amount) AS max_salary,
            AVG(s.amount) AS avg_salary
        FROM current_dept_emp cde
        JOIN department d ON cde.dept_no = d.dept_no
        JOIN salary s ON cde.emp_no = s.emp_no
        WHERE s.to_date = '9999-01-01'
        GROUP BY d.dept_name
        ORDER BY avg_salary DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n📊 Salary Range by Department:")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 2. TOP 10 HIGHEST PAID EMPLOYEES
# =========================
def top_10_highest_paid(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            e.emp_no,
            e.first_name,
            e.last_name,
            d.dept_name,
            t.title,
            s.amount
        FROM employee e
        JOIN current_dept_emp cde ON e.emp_no = cde.emp_no
        JOIN department d ON cde.dept_no = d.dept_no
        JOIN title t ON e.emp_no = t.emp_no AND t.to_date = '9999-01-01'
        JOIN salary s ON e.emp_no = s.emp_no AND s.to_date = '9999-01-01'
        ORDER BY s.amount DESC
        LIMIT 10;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n💰 Top 10 Highest Paid Employees:")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 3. AVERAGE SALARY BY TITLE
# =========================
def avg_salary_by_title(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            t.title,
            AVG(s.amount) AS avg_salary
        FROM employee e
        JOIN title t ON e.emp_no = t.emp_no
        JOIN salary s ON e.emp_no = s.emp_no
        WHERE t.to_date = '9999-01-01'
          AND s.to_date = '9999-01-01'
        GROUP BY t.title
        ORDER BY avg_salary DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n🧑‍💼 Average Salary by Title:")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 4. UNUSUAL SALARY CHANGES (> 50% INCREASE)
# =========================
def unusual_salary_changes(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            s1.emp_no,
            s1.amount AS old_salary,
            s2.amount AS new_salary,
            ROUND(((s2.amount - s1.amount) / s1.amount) * 100, 2) AS increase_percent
        FROM salary s1
        JOIN salary s2 
            ON s1.emp_no = s2.emp_no
            AND s1.to_date = s2.from_date
        WHERE s1.amount > 0
          AND ((s2.amount - s1.amount) / s1.amount) > 0.5;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n⚠️ Unusual Salary Increases (>50%):")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 5. MANAGER VS NON-MANAGER SALARY COMPARISON
# =========================
def manager_vs_nonmanager(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            CASE 
                WHEN dm.emp_no IS NOT NULL THEN 'Manager'
                ELSE 'Non-Manager'
            END AS role_type,
            AVG(s.amount) AS avg_salary
        FROM employee e
        LEFT JOIN dept_manager dm ON e.emp_no = dm.emp_no
        JOIN salary s ON e.emp_no = s.emp_no
        WHERE s.to_date = '9999-01-01'
        GROUP BY role_type;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n👔 Manager vs Non-Manager Salary:")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# MAIN
# =========================
def main():
    conn = create_connection()

    if conn is None:
        return

    salary_range_by_department(conn)
    top_10_highest_paid(conn)
    avg_salary_by_title(conn)
    unusual_salary_changes(conn)
    manager_vs_nonmanager(conn)

    conn.close()
    print("\n🔚 Analysis completed")


if __name__ == "__main__":
    main()