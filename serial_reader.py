# File: serial_reader.py

import serial
import sqlite3
import joblib
import datetime
import time
import pandas as pd
import numpy as np

# Configuration
PORT = 'COM7'
BAUD_RATE = 115200
MODEL_PATH = 'air_quality_model.pkl'
ENCODER_PATH = 'label_encoder.pkl'
DB_PATH = 'air_quality.db'

# Load trained model and label encoder
try:
    model = joblib.load(MODEL_PATH)
    label_encoder = joblib.load(ENCODER_PATH)
    print("✅ Model and label encoder loaded.")
except FileNotFoundError:
    print("❌ Error: Model or label encoder file not found. Please run train_model.py first.")
    exit()

# Define feature columns
feature_names = ['temperature', 'humidity', 'co2', 'pressure', 'gas']

# Create / connect DB
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute('''
CREATE TABLE IF NOT EXISTS live_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    temperature REAL,
    humidity REAL,
    co2 INTEGER,
    pressure REAL,
    gas INTEGER,
    predicted_label TEXT,
    timestamp TEXT
)
''')
conn.commit()

# Open Serial Port
try:
    ser = serial.Serial(PORT, BAUD_RATE, timeout=2)
    time.sleep(2)
    ser.reset_input_buffer()
    print(f"📡 Listening to sensor on {PORT}...")
except serial.SerialException as e:
    print(f"❌ Error: Could not open serial port {PORT}. Please check the connection and port number.")
    print("Example: 'COM3' or '/dev/ttyUSB0'.")
    exit()

try:
    while True:
        line = ser.readline().decode('utf-8').strip()
        if not line:
            continue

        try:
            # Expecting: temp, humid, co2, pressure, gas (5 values)
            parts = [float(p) for p in line.split(',')]
            
            if len(parts) != 5:
                print(f"❌ Invalid data format. Expected 5 values, but got {len(parts)}: {line}")
                continue

            temperature, humidity, co2, pressure, gas = parts
            
            # Prepare features for prediction
            df = pd.DataFrame([[temperature, humidity, co2, pressure, gas]], columns=feature_names)
            prediction = model.predict(df)
            label = label_encoder.inverse_transform(prediction)[0]
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Store to DB
            cursor.execute('''
                INSERT INTO live_data (temperature, humidity, co2, pressure, gas, predicted_label, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (temperature, humidity, co2, pressure, gas, label, timestamp))
            conn.commit()

            print(f"[{timestamp}] → Temp:{temperature:.2f}°C, Humid:{humidity:.2f}%, CO2:{co2}ppm, Press:{pressure:.2f}hPa, Gas:{gas:.0f} → Label:{label}")

        except ValueError as e:
            print(f"⚠️ Error parsing data. Check sensor output format: {line}. Error: {e}")
        except Exception as e:
            print(f"⚠️ An unexpected error occurred: {e}")

except KeyboardInterrupt:
    print("🛑 Stopped by user.")
finally:
    ser.close()
    conn.close()