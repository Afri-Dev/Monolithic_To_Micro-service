import sqlite3
from pathlib import Path

db_path = Path('instance/tasks.db')
if not db_path.exists():
    print("Database file not found!")
    exit(1)

conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

# List all tables
print("\nTables in the database:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print(cursor.fetchall())

# Show task table structure
print("\nTask table structure:")
cursor.execute("PRAGMA table_info(task);")
print(cursor.fetchall())

# Show all tasks
print("\nAll tasks:")
cursor.execute("SELECT * FROM task;")
for row in cursor.fetchall():
    print(row)

conn.close()
