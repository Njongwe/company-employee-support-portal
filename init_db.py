import os
import sqlite3

# Allow the database location to be configured
DATABASE_PATH = os.environ.get(
    "DATABASE_PATH",
    "database/support.db"
)

# Create the database directory if necessary
database_directory = os.path.dirname(DATABASE_PATH)

if database_directory:
    os.makedirs(database_directory, exist_ok=True)

# Connect to the database
connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

# Create the original table if it does not exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS support_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    problem TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Check which columns already exist
cursor.execute("PRAGMA table_info(support_requests)")
existing_columns = [column[1] for column in cursor.fetchall()]

# Add email if it does not exist
if "email" not in existing_columns:
    cursor.execute(
        "ALTER TABLE support_requests ADD COLUMN email TEXT"
    )
    print("Email column added successfully!")

# Add telephone if it does not exist
if "telephone" not in existing_columns:
    cursor.execute(
        "ALTER TABLE support_requests ADD COLUMN telephone TEXT"
    )
    print("Telephone column added successfully!")

# Save changes and close the connection
connection.commit()
connection.close()

print("Database initialization and migration completed!")
