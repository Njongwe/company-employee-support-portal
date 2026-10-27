import os
import sqlite3

os.makedirs("database", exist_ok=True)

connection = sqlite3.connect("database/support.db")

cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS support_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    problem TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

connection.commit()
connection.close()

print("Database and support_requests table created successfully!")
