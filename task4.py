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
# 1. CURRENT DEPARTMENT MANAGERS + TENURE
# =========================
def current_managers(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            d.dept_name,
            e.emp_no,
            e.first_name,
            e.last_name,
            dm.from_date,
            dm.to_date,
            DATEDIFF(dm.to_date, dm.from_date) AS tenure_days
        FROM dept_manager dm
        JOIN employee e ON dm.emp_no = e.emp_no
        JOIN department d ON dm.dept_no = d.dept_no
        WHERE dm.to_date = '9999-01-01';
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n👔 Current Department Managers:")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 2. REPORTING STRUCTURE (MANAGER → EMPLOYEES)
# =========================
def manager_employee_structure(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            d.dept_name,
            m.emp_no AS manager_id,
            CONCAT(m.first_name, ' ', m.last_name) AS manager_name,
            e.emp_no AS employee_id,
            CONCAT(e.first_name, ' ', e.last_name) AS employee_name
        FROM current_dept_emp cde
        JOIN department d ON cde.dept_no = d.dept_no
        JOIN employee e ON cde.emp_no = e.emp_no
        JOIN dept_manager dm ON dm.dept_no = cde.dept_no AND dm.to_date = '9999-01-01'
        JOIN employee m ON dm.emp_no = m.emp_no
        LIMIT 20;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n🏢 Reporting Structure (Manager → Employees):")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 3. AVERAGE TEAM SIZE PER MANAGER
# =========================
def avg_team_size_per_manager(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            dm.emp_no AS manager_id,
            COUNT(cde.emp_no) AS team_size
        FROM dept_manager dm
        JOIN current_dept_emp cde ON dm.dept_no = cde.dept_no
        WHERE dm.to_date = '9999-01-01'
        GROUP BY dm.emp_no;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    avg_team_size = sum([r[1] for r in rows]) / len(rows)

    print("\n👥 Average Team Size per Manager:", round(avg_team_size, 2))

    print("\n📊 Individual Team Sizes:")
    for row in rows:
        print(f"Manager {row[0]} → {row[1]} employees")

    cursor.close()


# =========================
# 4. DEPARTMENTS WITH MANAGER TURNOVER
# =========================
def manager_turnover(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            d.dept_name,
            COUNT(dm.emp_no) AS manager_changes
        FROM dept_manager dm
        JOIN department d ON dm.dept_no = d.dept_no
        GROUP BY dm.dept_no
        ORDER BY manager_changes DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n🔄 Department Manager Turnover:")
    for row in rows:
        print(row)

    cursor.close()


# =========================
# 5. EMPLOYEE TENURE PER DEPARTMENT
# =========================
def employee_tenure(conn):
    cursor = conn.cursor()

    query = """
        SELECT 
            d.dept_name,
            AVG(DATEDIFF(de.to_date, de.from_date)) AS avg_tenure_days
        FROM dept_emp de
        JOIN department d ON de.dept_no = d.dept_no
        GROUP BY d.dept_name;
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    print("\n⏳ Average Employee Tenure per Department:")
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

    current_managers(conn)
    manager_employee_structure(conn)
    avg_team_size_per_manager(conn)
    manager_turnover(conn)
    employee_tenure(conn)

    conn.close()
    print("\n🔚 Analysis completed")


if __name__ == "__main__":
    main()