# File: app1.py
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, after_this_request
import tempfile
import shutil
import sqlite3
import os
import datetime
import joblib
import numpy as np
import random
import string
import smtplib
from email.mime.text import MIMEText
import boto3
from botocore.exceptions import NoCredentialsError

app = Flask(__name__)
app.secret_key = 'your_strong_secret_key_here_make_it_long_and_random!' # Use a strong, unique key

# --- Configuration for AWS S3 and Email Alerts ---
# AWS S3 Settings
# AWS S3 Settings
S3_BUCKET = "smartsense-reports"  # <-- REPLACE with your bucket name
AWS_REGION = "eu-north-1"     # <-- REPLACE with your bucket's region (e.g., 'us-east-1')

# Add these lines for direct credential setup
AWS_ACCESS_KEY = "AKIAZG5U4KAJCHKUTAMN" # REPLACE with your AWS Access Key ID
AWS_SECRET_KEY = "9QvSXG7EfNF6LDI58XH+tHyQBk8DRhySk/ePtbed" # REPLACE with your AWS Secret Access Key

# Email Alert Settings
EMAIL_ADDRESS = "sowjus345@gmail.com"      # <-- REPLACE with your sender email
EMAIL_PASSWORD = "svjf qooi zmob rpxf"        # <-- REPLACE with your generated app password

# Paths
USER_DB = 'smartsense.db'
SENSOR_DB = 'air_quality.db'
MODEL_PATH = 'air_quality_model.pkl'
LABEL_ENCODER_PATH = 'label_encoder.pkl'
ALERT_STATUS_FILE = 'alert_status.txt' # NEW: File to prevent alert spam

# Load the trained model and label encoder
model = None
label_encoder = None

try:
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print(f"✅ Model loaded successfully from {MODEL_PATH}")
    else:
        print(f"⚠️ Warning: Model file not found at {MODEL_PATH}. Prediction functionality might be limited.")
except Exception as e:
    print(f"❌ Error loading model from {MODEL_PATH}: {e}")

try:
    if os.path.exists(LABEL_ENCODER_PATH):
        label_encoder = joblib.load(LABEL_ENCODER_PATH)
        print(f"✅ Label encoder loaded successfully from {LABEL_ENCODER_PATH}")
    else:
        print(f"⚠️ Warning: Label encoder file not found at {LABEL_ENCODER_PATH}. Predicted labels might be raw numerical values.")
except Exception as e:
    print(f"❌ Error loading label encoder from {LABEL_ENCODER_PATH}: {e}")

# Function to generate unique SMRT user ID
def generate_unique_smrt_id(cursor):
    while True:
        random_num = ''.join(random.choices(string.digits, k=6))
        new_user_id = f"SMRT{random_num}"
        cursor.execute('SELECT user_id FROM users WHERE user_id=?', (new_user_id,))
        if not cursor.fetchone():
            return new_user_id

# Function to send an alert email
def send_alert_email(subject, body, to_email):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = to_email
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())
        print(f"✅ Alert email sent to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send email alert: {e}")
        return False

# NEW: Functions to manage alert status to prevent spamming
def get_last_alert_status():
    if os.path.exists(ALERT_STATUS_FILE):
        with open(ALERT_STATUS_FILE, 'r') as f:
            return f.read().strip()
    return "Good" # Default status

def set_last_alert_status(status):
    with open(ALERT_STATUS_FILE, 'w') as f:
        f.write(status)

@app.route('/')
def home():
    return render_template('indexbone.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')
        mobile = request.form.get('mobile')
        city = request.form.get('city')
        state = request.form.get('state')
        country = request.form.get('country')
        building_type = request.form.get('building_type')
        password = request.form.get('password')

        if not all([first_name, last_name, email, mobile, city, state, country, building_type, password]):
            flash("All fields are required!", 'danger')
            return render_template('register.html')

        conn = sqlite3.connect(USER_DB)
        c = conn.cursor()
        
        c.execute('SELECT email FROM users WHERE email=?', (email,))
        if c.fetchone():
            conn.close()
            flash("Email already registered. Please use a different one or login.", 'danger')
            return render_template('register.html')

        generated_user_id = generate_unique_smrt_id(c)
        
        try:
            c.execute('''
                INSERT INTO users (user_id, first_name, last_name, email, mobile, city, state, country, building_type, password)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (generated_user_id, first_name, last_name, email, mobile, city, state, country, building_type, password))
            conn.commit()
            
            session['new_user_id'] = generated_user_id
            flash("Registration successful! Please login.", 'success')
            return redirect(url_for('login'))
        except sqlite3.Error as e:
            flash(f"Database error during registration: {e}", 'danger')
            conn.rollback()
        finally:
            conn.close()
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    new_user_id = session.pop('new_user_id', None) 

    if request.method == 'POST':
        user_id = request.form.get('user_id')
        password = request.form.get('password')

        if not user_id or not password:
            flash("Both User ID and Password are required.", 'danger')
            return render_template('login.html', new_user_id=new_user_id)

        conn = sqlite3.connect(USER_DB)
        c = conn.cursor()
        c.execute('SELECT user_id, password FROM users WHERE user_id=? AND password=?', (user_id, password))
        user_match = c.fetchone()
        conn.close()

        if user_match:
            session['user_id'] = user_id
            flash(f"Welcome, {user_id}!", 'success')
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid User ID or Password.", 'danger')
            return render_template('login.html', new_user_id=new_user_id)
    
    return render_template('login.html', new_user_id=new_user_id)

@app.route('/dashboard')
def dashboard():
    user_id_session = session.get('user_id')
    if not user_id_session:
        flash("You must be logged in to view the dashboard.", 'warning')
        return redirect(url_for('login'))

    conn_user = sqlite3.connect(USER_DB)
    user_cursor = conn_user.cursor()
    user_cursor.execute('SELECT id, user_id, first_name, last_name, email, mobile, city, state, country, building_type FROM users WHERE user_id=?', (user_id_session,))
    user = user_cursor.fetchone()
    conn_user.close()

    if not user:
        flash("User details not found in database. Please re-login.", 'danger')
        session.pop('user_id', None)
        return redirect(url_for('login'))

    conn_sensor = sqlite3.connect(SENSOR_DB)
    sensor_cursor = conn_sensor.cursor()
    sensor_cursor.execute('''
    SELECT temperature, humidity, co2, pressure, gas, timestamp, predicted_label
    FROM live_data
    ORDER BY id DESC
    LIMIT 1
''')
    row = sensor_cursor.fetchone()
    conn_sensor.close()

    sensor_data = {}
    predicted_label = "N/A"
    alert_message = None

    if row:
        temperature, humidity, co2, pressure, gas, timestamp, stored_predicted_label = row
        
        predicted_label = stored_predicted_label
        last_alert_status = get_last_alert_status()
        user_email_for_alert = user[4]
        
        if predicted_label.lower() == "poor" and last_alert_status != "Poor":
            subject = "SmartSense ALERT: Poor Air Quality Detected"
            body = f"Hello {user[2]},\n\nThe air quality in your area is currently classified as POOR. It is highly recommended to take immediate action. Consider:\n\n- Opening windows for fresh air if outdoor air quality is better.\n- Turning on an air purifier and ensuring it is set to a high setting.\n- Limiting outdoor activity and wearing a mask if you must go outside.\n\nYour health is our priority.\nSmartSense Team"
            if send_alert_email(subject, body, user_email_for_alert):
                set_last_alert_status("Poor")
            alert_message = "❌ Alert: Air quality is Poor! Take action immediately."
        
        elif predicted_label.lower() == "moderate" and last_alert_status != "Moderate":
            subject = "SmartSense Notification: Moderate Air Quality Detected"
            body = f"Hello {user[2]},\n\nThe air quality in your area is currently classified as MODERATE. It is advised to be aware of your environment. Consider:\n\n- Increasing ventilation by opening windows.\n- Using an air purifier.\n- Monitoring the air quality regularly.\n\nThank you,\nSmartSense Team"
            if send_alert_email(subject, body, user_email_for_alert):
                set_last_alert_status("Moderate")
            alert_message = "⚠️ Warning: Air quality is Moderate!"
        
        elif predicted_label.lower() == "good" and last_alert_status != "Good":
            set_last_alert_status("Good")
            # No email sent for good air quality

        sensor_data = {
            'temperature': round(temperature, 2),
            'humidity': round(humidity, 2),
            'co2': int(co2),
            'pressure': round(pressure, 2),
            'gas': int(gas),
            'predicted_label': predicted_label,
            'timestamp': timestamp
        }
    else:
        flash("No sensor data found yet. Please wait for data to be collected.", 'info')

    user_data = {
        'id': user[0],
        'user_id': user[1],
        'first_name': user[2],
        'last_name': user[3],
        'email': user[4],
        'mobile': user[5],
        'city': user[6],
        'state': user[7],
        'country': user[8],
        'building_type': user[9]
    }

    return render_template('dashboard1.html', user=user_data, data=sensor_data, alert_message=alert_message)


@app.route('/download_report_txt')
def download_report_txt():
    user_id_session = session.get('user_id')
    if not user_id_session:
        flash("You must be logged in to download the report.", 'warning')
        return redirect(url_for('login'))

    conn_user = sqlite3.connect(USER_DB)
    user_cursor = conn_user.cursor()
    user_cursor.execute('SELECT id, user_id, first_name, last_name, email, mobile, city, state, country, building_type FROM users WHERE user_id=?', (user_id_session,))
    user = user_cursor.fetchone()
    conn_user.close()

    if not user:
        flash("User details not found.", 'danger')
        return redirect(url_for('dashboard'))

    conn_sensor = sqlite3.connect(SENSOR_DB)
    sensor_cursor = conn_sensor.cursor()
    sensor_cursor.execute('''
        SELECT temperature, humidity, co2, pressure, gas, predicted_label, timestamp
        FROM live_data
        ORDER BY id DESC
        LIMIT 1
    ''')
    data = sensor_cursor.fetchone()
    conn_sensor.close()

    if not data:
        flash("No live sensor data available to generate report.", 'info')
        return redirect(url_for('dashboard'))

    temperature, humidity, co2, pressure, gas, label, timestamp = data

    report_lines = [
        f"SmartSense Air Quality Report - {timestamp}",
        "--------------------------------------------",
        f"User ID: {user[1]}",
        f"Name   : {user[2]} {user[3]}",
        f"Email  : {user[4]}",
        f"Mobile : {user[5]}",
        f"City   : {user[6]}, State: {user[7]}, Country: {user[8]}",
        f"Building Type: {user[9]}",
        "",
        f"Temperature : {temperature:.2f} °C",
        f"Humidity    : {humidity:.2f} %",
        f"CO2 Level   : {co2} ppm",
        f"Pressure    : {pressure:.2f} hPa",
        f"Gas Value   : {gas} Ω",
        "",
        f"Predicted Air Quality: {label}",
        "--------------------------------------------"
    ]

    timestamp_str = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"air_quality_report_{user_id_session}_{timestamp_str}.txt"
    # Note: We are no longer using 'static_folder' for the filepath here
    # as send_file can directly serve from a temporary location.
    filepath = os.path.join(app.root_path, filename) # This creates the file in the app's root

    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(report_lines))
        
        # This is the crucial part: tell Flask to delete the file AFTER the response is sent
        @after_this_request
        def remove_file(response):
            try:
                os.remove(filepath)
            except Exception as error:
                app.logger.error("Error removing downloaded file: %s", error)
            return response

        return send_file(filepath, as_attachment=True, mimetype='text/plain', download_name=filename)

    except Exception as e:
        print(f"Error generating or sending report: {e}")
        flash(f"Error generating report: {e}. Please try again.", 'danger')
        return redirect(url_for('dashboard'))

@app.route('/upload', methods=['POST'])
def upload_report_to_s3():
    # This function remains unchanged
    user_id_session = session.get('user_id')
    if not user_id_session:
        flash("You must be logged in to upload the report.", 'warning')
        return redirect(url_for('login'))
        
    conn_user = sqlite3.connect(USER_DB)
    user_cursor = conn_user.cursor()
    user_cursor.execute('SELECT id, user_id, first_name, last_name, email, mobile, city, state, country, building_type FROM users WHERE user_id=?', (user_id_session,))
    user = user_cursor.fetchone()
    conn_user.close()

    if not user:
        flash("User details not found.", 'danger')
        return redirect(url_for('dashboard'))

    conn_sensor = sqlite3.connect(SENSOR_DB)
    sensor_cursor = conn_sensor.cursor()
    sensor_cursor.execute('''
        SELECT temperature, humidity, co2, pressure, gas, predicted_label, timestamp
        FROM live_data
        ORDER BY id DESC
        LIMIT 1
    ''')
    data = sensor_cursor.fetchone()
    conn_sensor.close()

    if not data:
        flash("No live sensor data available to upload.", 'info')
        return redirect(url_for('dashboard'))

    temperature, humidity, co2, pressure, gas, label, timestamp = data

    report_lines = [
        f"SmartSense Air Quality Report - {timestamp}",
        "--------------------------------------------",
        f"User ID: {user[1]}",
        f"Name   : {user[2]} {user[3]}",
        f"Email  : {user[4]}",
        f"Mobile : {user[5]}",
        f"City   : {user[6]}, State: {user[7]}, Country: {user[8]}",
        f"Building Type: {user[9]}",
        "",
        f"Temperature : {temperature:.2f} °C",
        f"Humidity    : {humidity:.2f} %",
        f"CO2 Level   : {co2} ppm",
        f"Pressure    : {pressure:.2f} hPa",
        f"Gas Value   : {gas} Ω",
        "",
        f"Predicted Air Quality: {label}",
        "--------------------------------------------"
    ]

    timestamp_str = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"air_quality_report_{user_id_session}_{timestamp_str}.txt"
    static_folder = os.path.join(app.root_path, 'static')
    filepath = os.path.join(static_folder, filename)

    if not os.path.exists(static_folder):
        os.makedirs(static_folder)

    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(report_lines))
        
        s3 = boto3.client('s3', region_name=AWS_REGION, aws_access_key_id=AWS_ACCESS_KEY, aws_secret_access_key=AWS_SECRET_KEY)
        s3.upload_file(filepath, S3_BUCKET, filename)
        
        flash(f"Report '{filename}' uploaded successfully to S3 bucket '{S3_BUCKET}'!", 'success')
    
    except NoCredentialsError:
        print("AWS credentials not found. Check environment variables or configuration.")
        flash("AWS credentials not found. Please contact support.", 'danger')
    except Exception as e:
        print(f"Error uploading report to S3: {e}")
        flash(f"Failed to upload report to cloud. Error: {e}", 'danger')
    finally:
        if os.path.exists(filepath):
            os.remove(filepath) # Clean up the local file after upload

    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash("You have been logged out.", 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)