#include <Wire.h>
#include <Adafruit_Sensor.h>
#include "Adafruit_BME680.h"

#define SEALEVELPRESSURE_HPA (1013.25)

Adafruit_BME680 bme;  // I2C

void setup() {
  Serial.begin(115200);
  while (!Serial);

  if (!bme.begin()) {
    Serial.println("Could not find BME680 sensor!");
    while (1);
  }

  // Configure oversampling
  bme.setTemperatureOversampling(BME680_OS_8X);
  bme.setHumidityOversampling(BME680_OS_2X);
  bme.setPressureOversampling(BME680_OS_4X);
  bme.setGasHeater(320, 150); // 320°C for 150 ms
}

void loop() {
  if (!bme.performReading()) {
    Serial.println("Failed to perform reading");
    delay(2000);
    return;
  }

  // Read values
  float temperature = bme.temperature;              // °C
  float humidity = bme.humidity;                   // %
  float pressure = bme.pressure / 100.0;           // hPa
  uint32_t gas_raw = bme.gas_resistance;           // in Ohms

  // Simulate CO2 based on gas resistance (Ohms)
  int co2;
  if (gas_raw < 10000) {
    co2 = map(gas_raw, 5000, 10000, 2000, 1200);
  } else if (gas_raw >= 10000 && gas_raw < 20000) {
    co2 = map(gas_raw, 10000, 20000, 1200, 1000);
  } else if (gas_raw >= 20000 && gas_raw < 30000) {
    co2 = map(gas_raw, 20000, 30000, 1000, 800);
  } else if (gas_raw >= 30000 && gas_raw < 50000) {
    co2 = map(gas_raw, 30000, 50000, 800, 600);
  } else {
    co2 = 600; // For gas > 50000 (very clean air)
  }

  // Output data in the format: temperature,humidity,co2,pressure,gas
  Serial.print(temperature); Serial.print(",");
  Serial.print(humidity); Serial.print(",");
  Serial.print(co2); Serial.print(",");
  Serial.print(pressure); Serial.print(",");
  Serial.println(gas_raw);

  delay(5000); // Wait for 5 seconds
}
