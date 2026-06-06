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
# 1. TITLE CHANGES + DEPT TRANSFERS PER EMPLOYEE
# =========================
def count_changes_per_employee(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            e.emp_no,
            e.first_name,
            e.last_name,
            COUNT(DISTINCT t.title) AS title_changes,
            COUNT(DISTINCT de.dept_no) AS department_changes
        FROM employee e
        JOIN title t ON e.emp_no = t.emp_no
        JOIN dept_emp de ON e.emp_no = de.emp_no
        GROUP BY e.emp_no, e.first_name, e.last_name
        ORDER BY title_changes DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n📊 Title & Department Changes per Employee (sample 10):")
    for row in rows[:10]:
        print(row)

    cursor.close()


# =========================
# 2. EMPLOYEES WITH PROMOTIONS (TITLE CHANGES OVER TIME)
# =========================
def promoted_employees(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            emp_no,
            COUNT(*) AS title_count
        FROM title
        GROUP BY emp_no
        HAVING COUNT(*) > 1
        ORDER BY title_count DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n⬆️ Employees with Promotions (title changes > 1):")
    for row in rows[:10]:
        print(row)

    cursor.close()


# =========================
# 3. AVERAGE TIME BETWEEN PROMOTIONS
# =========================
def avg_time_between_promotions(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            emp_no,
            AVG(DATEDIFF(next_from_date, from_date)) AS avg_days_between_promotions
        FROM (
            SELECT 
                emp_no,
                from_date,
                LEAD(from_date) OVER (PARTITION BY emp_no ORDER BY from_date) AS next_from_date
            FROM title
        ) t
        WHERE next_from_date IS NOT NULL
        GROUP BY emp_no;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n⏳ Average Time Between Promotions (sample 10):")
    for row in rows[:10]:
        print(row)

    cursor.close()


# =========================
# 4. MOST COMMON CAREER PATHS
# =========================
def career_paths(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            GROUP_CONCAT(title ORDER BY from_date SEPARATOR ' → ') AS career_path,
            COUNT(*) AS frequency
        FROM title
        GROUP BY emp_no
        HAVING COUNT(*) > 1
        ORDER BY frequency DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n🧭 Most Common Career Paths (sample 10):")
    for row in rows[:10]:
        print(row)

    cursor.close()


# =========================
# 5. COMPLETE CAREER HISTORY FUNCTION
# =========================
def employee_career_history(conn, emp_no):
    cursor = conn.cursor()

    print(f"\n📁 Career history for employee {emp_no}")

    # Titles history
    cursor.execute("""
        SELECT title, from_date, to_date
        FROM title
        WHERE emp_no = %s
        ORDER BY from_date;
    """, (emp_no,))
    titles = cursor.fetchall()

    print("\n🎓 Titles:")
    for row in titles:
        print(row)

    # Department history
    cursor.execute("""
        SELECT d.dept_name, de.from_date, de.to_date
        FROM dept_emp de
        JOIN department d ON de.dept_no = d.dept_no
        WHERE de.emp_no = %s
        ORDER BY de.from_date;
    """, (emp_no,))
    depts = cursor.fetchall()

    print("\n🏢 Departments:")
    for row in depts:
        print(row)

    cursor.close()


# =========================
# MAIN
# =========================
def main():
    conn = create_connection()
    if conn is None:
        return

    count_changes_per_employee(conn)
    promoted_employees(conn)
    avg_time_between_promotions(conn)
    career_paths(conn)

    # Example employee career history (change ID if you want)
    employee_career_history(conn, 10001)

    conn.close()
    print("\n🔚 Analysis completed")


if __name__ == "__main__":
    main()