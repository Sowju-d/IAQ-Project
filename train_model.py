# File: train_model.py

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os

print("Starting a new, more sensitive dataset generation and model training...")

# Paths
MODEL_PATH = 'air_quality_model.pkl'
ENCODER_PATH = 'label_encoder.pkl'

# Corrected data generation to match your observed sensor values
def simulate_condition_corrected(label, size):
    data = []
    for _ in range(size):
        if label == "Good":
            # Very specific ranges based on your logs
            temp = np.random.uniform(25, 27)
            humidity = np.random.uniform(75, 85)
            co2 = np.random.uniform(500, 700) # Slightly wider range for better model training
            pressure = np.random.uniform(911, 912)
            gas = np.random.uniform(89999, 99000)

        elif label == "Moderate":
            # Ranges just above the observed "Good" values
            temp = np.random.uniform(27, 30)
            humidity = np.random.uniform(65, 75)
            co2 = np.random.uniform(701, 1000)
            pressure = np.random.uniform(912, 913)
            gas = np.random.uniform(72001, 89991)

        elif label == "Poor":
            # Significant deviation from "Good" values
            temp = np.random.uniform(30, 40)
            humidity = np.random.uniform(40, 65)
            co2 = np.random.uniform(1001, 2000)
            pressure = np.random.uniform(913, 915)
            gas = np.random.uniform(60000, 7200)

        data.append([round(temp, 2), round(humidity, 2), int(co2), round(pressure, 2), int(gas), label])
    return data

# Generate a new, more sensitive dataset
good_data = simulate_condition_corrected("Good", 3334)
moderate_data = simulate_condition_corrected("Moderate", 3333)
poor_data = simulate_condition_corrected("Poor", 3333)

all_data = good_data + moderate_data + poor_data
np.random.shuffle(all_data)

df = pd.DataFrame(all_data, columns=["temperature", "humidity", "co2", "pressure", "gas", "label"])

# Save the new dataset
df.to_csv("simulated_air_quality_dataset.csv", index=False)
print("✅ New, more sensitive dataset created and saved.")

# Now, proceed with model training
X = df[['temperature', 'humidity', 'co2', 'pressure', 'gas']]
y = df['label']

# Encode labels
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)
print(f"✅ Labels encoded. Found {len(label_encoder.classes_)} classes: {label_encoder.classes_}")

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)

# Train the RandomForestClassifier model
model = RandomForestClassifier(n_estimators=200, max_depth=12, random_state=42)
model.fit(X_train, y_train)
print("✅ Model trained successfully.")

# Save the trained model and label encoder
joblib.dump(model, MODEL_PATH)
joblib.dump(label_encoder, ENCODER_PATH)
print(f"✅ Model saved to {MODEL_PATH}")
print(f"✅ Label encoder saved to {ENCODER_PATH}")

print("Model training complete.")