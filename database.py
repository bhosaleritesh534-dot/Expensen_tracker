import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Ritesh@123",   # change this
    "database": "expense_tracker"
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INT AUTO_INCREMENT PRIMARY KEY,
            amount DECIMAL(10,2) NOT NULL,
            category VARCHAR(50),
            note VARCHAR(255),
            date DATE
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

def add_expense(amount, category, note, date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO expenses (amount, category, note, date) VALUES (%s, %s, %s, %s)",
        (amount, category, note, date)
    )
    conn.commit()
    cursor.close()
    conn.close()

def get_expenses():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, date, category, amount, note FROM expenses")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def get_total():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(amount) FROM expenses")
    total = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return total or 0

def delete_expense(expense_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
    conn.commit()
    cursor.close()
    conn.close()