Back-End and Logic Files
app1.py: This is the Core Back-End Server built with Flask. It defines all the REST API endpoints, loads the trained ML model, and executes back-end processes like running ML inference, managing user authentication, sending email alerts, and logging data to AWS S3.

train_model.py: This script handles the Machine Learning pipeline. Its function is to perform data cleaning, feature engineering, train the Random Forest Classifier on the CSV dataset, and save the resulting model file for deployment.

serial_reader.py: This utility acts as the IoT Simulation Client. It generates or reads simulated sensor data and sends active POST requests to the /data API endpoint in app1.py, mimicking the functionality of the ESP32 device.

Data and Model Files
simulated_air_quality_dataset.csv: The raw training dataset used by train_model.py to create and validate the air quality classification model.

Front-End and User Interface Files
dashboard1.html: The main Real-Time Dashboard. It contains the HTML structure and JavaScript logic required to repeatedly poll the back-end's /status API endpoint and dynamically update all sensor readings and the ML classification status.

indexbone.html: The Public Landing Page. This is a simple, unauthenticated entry page that provides project context and directs users to the login or registration forms.

login.html: The Authentication Form. This client-side form collects user credentials and sends them securely to a back-end API endpoint to establish a protected user session.

register.html: The Account Creation Form. This client-side form handles new user enrollment data and communicates with the back-end to persist new user accounts.
