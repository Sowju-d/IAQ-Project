# File: init_db.py (for smartsense.db)
import sqlite3

# Connect to SQLite database (it will be created if it doesn't exist)
conn = sqlite3.connect('smartsense.db')
cursor = conn.cursor()

# Create 'users' table - MATCHING app1.py's INSERT statements
# Added user_id, first_name, last_name, city, state, country
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT UNIQUE NOT NULL, -- User-defined ID for login
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    mobile TEXT,
    city TEXT,
    state TEXT,
    country TEXT,
    building_type TEXT, -- Aligned with 'building_type'
    password TEXT NOT NULL
)
''')

conn.commit()
conn.close()

print("✅ smartsense.db initialized and 'users' table created/verified successfully!")