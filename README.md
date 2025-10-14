
☁️ Intelligent Environment Monitoring System (IAQ-Project)
A full-stack, end-to-end IoT solution for real-time indoor air quality analysis using Flask, Machine Learning, and an ESP32 microcontroller.

🚀 Project Overview & Goal
The primary goal of this project was to build a system capable of continuous, autonomous air quality monitoring, delivering instant classification (Good, Moderate, Poor) using an integrated Machine Learning model. It serves as a comprehensive demonstration of skills across the entire software and hardware stack.

Key Features:
Real-Time Data Ingestion: Uses a custom REST API endpoint (POST /data) to receive data from the ESP32 sensor module.
ML-Powered Classification: Integrates a pre-trained Random Forest Classifier to assess air quality risk directly on the server.
Real-Time Dashboard: A responsive HTML/Tailwind CSS front-end updates every few seconds via a separate API (GET /status).
Alerting System: Triggers automated email alerts when air quality is classified as "Poor."
Cloud Persistence: Daily raw data logs are securely stored in an AWS S3 bucket for long-term analysis.

💻 Tech Stack & Architecture
This project showcases a versatile skill set across the IoT, Back-End, and Front-End domains.

Technology Stack:
Back-End & API
Technologies: Python (Flask), Joblib, AWS S3 SDK, SMTP
Purpose: Handles all API routing, ML model inference, data logging, and external services.

Front-End & Client
Technologies: HTML5, Tailwind CSS, Vanilla JavaScript
Purpose: Responsive user interface for visualization and real-time data polling.

Data & ML
Technologies: Random Forest Classifier (.joblib), CSV/Log Files, AWS S3
Purpose: Core data analysis and persistent storage.

Hardware/IoT
Technologies: ESP32, BME680 Sensor (or similar)
Purpose: Data acquisition and client-side API requests.

🖼️ Dashboard Screenshot



Home Page:Project landing and gateway to user authentication.
<img width="1875" height="917" alt="Home Page" src="https://github.com/user-attachments/assets/30f537ed-a427-465a-9fd8-c2c23a6cbc0f" />

Register Page: Front-end form for secure user onboarding and account creation.
<img width="1897" height="916" alt="RegisterPage" src="https://github.com/user-attachments/assets/26b2bf42-b44c-4b76-8015-702738231f75" />

Login Page: Authentication view securing all back-end API resources.
<img width="1885" height="902" alt="LoginPage" src="https://github.com/user-attachments/assets/be044932-d1d2-4b84-8cb8-ee86fc8bbb36" />

IAQ Overview Dashboard: Real-time display of sensor data and the ML model's classification status.
<img width="1909" height="923" alt="IAQOverview" src="https://github.com/user-attachments/assets/8f02e6d2-c835-400e-916b-885cb64f2634" />

Model Comparison: Visualization used to validate and justify the chosen ML model's performance.
<img width="1869" height="863" alt="ModelComparision" src="https://github.com/user-attachments/assets/f5831bdc-1d52-4c05-abfc-b00b79839ebe" />

Alert Message: Proof of back-end SMTP integration for automated email alerts.
<img width="1194" height="588" alt="AlertMessage" src="https://github.com/user-attachments/assets/e7787c8b-30e5-47d2-a690-9b65b5323ac5" />

Uploaded to AWS S3: Confirmation of AWS S3 cloud integration for persistent data logging.
<img width="1868" height="966" alt="UploadedToAWSS3" src="https://github.com/user-attachments/assets/80f7b231-200a-4b38-bb31-41e83286b9a6" />
