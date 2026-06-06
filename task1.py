import mysql.connector


# =========================
# 1. CONNECTION FUNCTION
# =========================
def create_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",        # change if needed (Docker port exposed)
            user="root",
            password="root",
            database="employee"
        )
        print("✅ Database connection successful")
        return conn

    except mysql.connector.Error as err:
        print(f"❌ Connection error: {err}")
        return None


# =========================
# 2. TOTAL EMPLOYEE COUNT
# =========================
def get_employee_count(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM employee;")
    count = cursor.fetchone()[0]
    print(f"\n👥 Total employees in database: {count}")
    cursor.close()


# =========================
# 3. ACTIVE EMPLOYEE COUNT
# =========================
def get_active_employee_count(conn):
    cursor = conn.cursor()

    query = """
        SELECT COUNT(*)
        FROM current_dept_emp;
    """

    cursor.execute(query)
    count = cursor.fetchone()[0]

    print(f"\n🟢 Active employees: {count}")
    cursor.close()


# =========================
# 4. ACTIVE EMPLOYEE DETAILS
# =========================
def get_active_employee_details(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            e.emp_no,
            e.first_name,
            e.last_name,
            d.dept_name,
            t.title,
            s.amount AS salary
        FROM current_dept_emp cde
        JOIN employee e ON cde.emp_no = e.emp_no
        JOIN department d ON cde.dept_no = d.dept_no
        JOIN title t ON e.emp_no = t.emp_no AND t.to_date = '9999-01-01'
        JOIN salary s ON e.emp_no = s.emp_no AND s.to_date = '9999-01-01'
        LIMIT 10;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n📋 Active Employees (sample 10):")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 5. ACTIVE EMPLOYEE DISTRIBUTION BY DEPARTMENT
# =========================
def get_department_distribution(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            d.dept_name,
            COUNT(*) AS active_employees
        FROM current_dept_emp cde
        JOIN department d ON cde.dept_no = d.dept_no
        GROUP BY d.dept_name
        ORDER BY active_employees DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n📊 Active Employees by Department:")
    for dept, count in rows:
        print(f"{dept}: {count}")

    cursor.close()


# =========================
# 6. MAIN FUNCTION
# =========================
def main():
    conn = create_connection()

    if conn is None:
        return

    # Step 1: total employees
    get_employee_count(conn)

    # Step 2: active employees count
    get_active_employee_count(conn)

    # Step 3: active employee details
    get_active_employee_details(conn)

    # Step 4: distribution
    get_department_distribution(conn)

    conn.close()
    print("\n🔚 Analysis completed successfully")


# =========================
# RUN SCRIPT
# =========================
if __name__ == "__main__":
    main()