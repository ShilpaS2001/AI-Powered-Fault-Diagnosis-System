#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <math.h>

Adafruit_MPU6050 mpu;

// Calibration offsets
float offsetX = 0, offsetY = 0, offsetZ = 0;

void setup(void) {
  Serial.begin(115200);
  if (!mpu.begin()) {
    Serial.println("Failed to find MPU6050 chip");
    while (1) { delay(10); }
  }

  // Set desired accelerometer range and filtering for best precision
  mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
  mpu.setFilterBandwidth(MPU6050_BAND_5_HZ);

  // Calibrate: take N readings at rest
  const int samples = 100;
  float sumX = 0, sumY = 0, sumZ = 0;
  Serial.println("Calibrating... Please ensure sensor is stationary.");
  delay(1000); // Small pause to stabilize

  for (int i = 0; i < samples; i++) {
    sensors_event_t a, g, temp;
    mpu.getEvent(&a, &g, &temp);
    sumX += a.acceleration.x;
    sumY += a.acceleration.y;
    sumZ += a.acceleration.z;
    delay(10); // 10ms between samples
  }
  offsetX = sumX / samples;
  offsetY = sumY / samples;
  offsetZ = sumZ / samples;

  Serial.print("Calibration offsets (m/s^2): X="); Serial.print(offsetX, 4);
  Serial.print(", Y="); Serial.print(offsetY, 4);
  Serial.print(", Z="); Serial.println(offsetZ, 4);

  Serial.println("Calibration done.");
  delay(500);
}

void loop() {
  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);

  // Zero-corrected accelerometer values
  float ax = a.acceleration.x - offsetX;
  float ay = a.acceleration.y - offsetY;
  float az = a.acceleration.z - offsetZ;

  // Vibration magnitude (zero-calibrated)
  float vibration = sqrt(ax * ax + ay * ay + az * az);

  Serial.print("Accel X: "); Serial.print(ax, 4); Serial.print(" m/s^2, ");
  Serial.print("Y: "); Serial.print(ay, 4); Serial.print(" m/s^2, ");
  Serial.print("Z: "); Serial.print(az, 4); Serial.print(" m/s^2 | ");
  Serial.print("Vibration Magnitude: "); Serial.println(vibration, 4);

  delay(200);
}
