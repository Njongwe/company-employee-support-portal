import os
import sqlite3
import subprocess
import sys


def test_database_creation_and_migration(tmp_path):

    # Create a temporary database location
    database_path = tmp_path / "support.db"

    # Run the database initialization script

    environment = os.environ.copy()
    environment["DATABASE_PATH"] = str(database_path)

    subprocess.run(
        [sys.executable, "init_db.py"],
        env=environment,
        check=True
    )

    # Check that the database file was created
    assert database_path.exists()

    # Check that the required columns exist
    connection = sqlite3.connect(database_path)

    cursor = connection.execute(
        "PRAGMA table_info(support_requests)"
    )

    columns = [column[1] for column in cursor.fetchall()]

    connection.close()

    assert "name" in columns
    assert "email" in columns
    assert "telephone" in columns
    assert "category" in columns
    assert "problem" in columns

def test_existing_database_migration_preserves_data(tmp_path):

    # Create a temporary database
    database_path = tmp_path / "existing-support.db"

    # Create the original Blue v1.0 table
    connection = sqlite3.connect(database_path)

    connection.execute("""
        CREATE TABLE support_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            problem TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Insert an existing employee request
    connection.execute("""
        INSERT INTO support_requests (name, category, problem)
        VALUES (?, ?, ?)
    """, ("Existing Employee", "Account Access", "Cannot log in"))

    connection.commit()
    connection.close()

    # Tell the migration script which database to use
    environment = os.environ.copy()
    environment["DATABASE_PATH"] = str(database_path)

    # Run the migration twice
    subprocess.run(
        [sys.executable, "init_db.py"],
        env=environment,
        check=True
    )

    subprocess.run(
        [sys.executable, "init_db.py"],
        env=environment,
        check=True
    )

    # Verify the migrated database
    connection = sqlite3.connect(database_path)

    cursor = connection.execute(
        "PRAGMA table_info(support_requests)"
    )

    columns = [column[1] for column in cursor.fetchall()]

    saved_request = connection.execute("""
        SELECT name, category, problem, email, telephone
        FROM support_requests
    """).fetchone()

    connection.close()

    # Confirm the new columns exist only once
    assert columns.count("email") == 1
    assert columns.count("telephone") == 1

    # Confirm the original employee record remains unchanged
    assert saved_request == (
        "Existing Employee",
        "Account Access",
        "Cannot log in",
        None,
        None
    )
