# File: init_air_quality_db.py
import sqlite3

# Connect to air_quality.db
conn = sqlite3.connect('air_quality.db')
cursor = conn.cursor()

# Create 'live_data' table as referenced in app1.py
# Added 'predicted_label' column for model output storage
cursor.execute('''
CREATE TABLE IF NOT EXISTS live_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT, -- To link sensor data to a specific user (optional, can be NULL)
    temperature REAL,
    humidity REAL,
    co2 INTEGER,
    pressure REAL,
    gas REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    predicted_label TEXT -- Removed the trailing comma here!
    -- Optional: FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
    -- Add the FK only if user_id in live_data *must* refer to an existing user
)
''')

conn.commit()
conn.close()

print("✅ air_quality.db initialized and 'live_data' table created/verified successfully!")