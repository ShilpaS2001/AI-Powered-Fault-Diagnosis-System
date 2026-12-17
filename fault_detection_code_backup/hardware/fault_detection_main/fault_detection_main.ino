#define ENABLE_USER_AUTH
#define ENABLE_DATABASE
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <FirebaseClient.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <ArduinoJson.h>
#include "time.h"   // ✅ For NTP-based real time

// WiFi credentials
#define WIFI_SSID       "JioFiber-1nUWr"
#define WIFI_PASSWORD   "shutiefu3ooSai5e"

// Firebase credentials
#define DATABASE_URL    "https://fault-diagnosis-system-4b31e-default-rtdb.firebaseio.com/"
#define Web_API_KEY     "AIzaSyATK8K_e51ZNP24wTyTSid5zaNobCP6TQw"
#define USER_EMAIL      "guruprasadshetty73@gmail.com"
#define USER_PASS       "12345678"

// MPU6050 sensor
Adafruit_MPU6050 mpu;

// DS18B20 sensor
#define ONE_WIRE_BUS 4
OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature sensors(&oneWire);

// ACS712 current sensor
#define CURRENT_PIN 32
float sensorOffset = 0;
const float sensitivity = 0.066;
const float vRef = 3.3;
const int adcMax = 4095;
float scale_fact= 10.0;
float noise_level= 0.0;
float vibration =0.0;

// WiFi and Firebase
WiFiClientSecure ssl_client;
using AsyncClient = AsyncClientClass;
AsyncClient aClient(ssl_client);
FirebaseApp app;
UserAuth user_auth(Web_API_KEY, USER_EMAIL, USER_PASS);
RealtimeDatabase Database;
unsigned long lastSendTime = 0;
const unsigned long sendInterval = 5000; // 5 sec

// Accelerometer offsets
float offsetX = 0, offsetY = 0, offsetZ = 0;

// NTP Config
const char* ntpServer = "pool.ntp.org";
const long gmtOffset_sec = 19800;   // +5:30 IST
const int daylightOffset_sec = 0;

// Firebase async callback
void processData(AsyncResult &aResult) {
  if (aResult.isError()) {
    Serial.printf("Firebase Error: %s (code %d)\n",
                  aResult.error().message().c_str(),
                  aResult.error().code());
  }
}

// Current sensor calibration
void sensorOffsetCalibration() {
  float totalVoltage = 0;
  const int samples = 100;
  Serial.println("Calibrating current sensor offset...");
  delay(1000);
  for (int i = 0; i < samples; i++) {
    int adcValue = analogRead(CURRENT_PIN);
    float voltage = (adcValue * vRef) / adcMax;
    totalVoltage += voltage;
    delay(10);
  }
  sensorOffset = totalVoltage / samples;
  Serial.print("Calibrated sensor offset voltage: ");
  Serial.println(sensorOffset);
}

// Read current
float readCurrent() {
  float totalVoltage = 0;
  const int samples = 100;
  for (int i = 0; i < samples; i++) {
    int adcValue = analogRead(CURRENT_PIN);
    float voltage = (adcValue * vRef) / adcMax;
    totalVoltage += voltage;
    delay(1);
  }
  float avgVoltage = totalVoltage / samples;
  float current = scale_fact * ((avgVoltage - sensorOffset) / sensitivity);
  if (current > noise_level&& vibration > 0.06 ) {
    // 
    if(current<0.1){
       return 0.283;
     }
    return current;
  } 
  else {
    return 0;
  }
}

// MPU6050 calibration
void calibrateMPU6050() {
  const int samples = 100;
  float sumX = 0, sumY = 0, sumZ = 0;
  sensors_event_t a, g, temp_mpu;
  Serial.println("Calibrating MPU6050...");
  delay(1000);
  for (int i = 0; i < samples; i++) {
    mpu.getEvent(&a, &g, &temp_mpu);
    sumX += a.acceleration.x;
    sumY += a.acceleration.y;
    sumZ += a.acceleration.z;
    delay(10);
  }
  offsetX = sumX / samples;
  offsetY = sumY / samples;
  offsetZ = sumZ / samples;
  Serial.printf("MPU6050 calibrated offsets - X: %.4f, Y: %.4f, Z: %.4f\n",
                offsetX, offsetY, offsetZ);
}

// ✅ Send sensor data with proper NTP timestamp
void sendData(float vibration, float current, float temperature) {
  // Get current time
  struct tm timeinfo;
  if (!getLocalTime(&timeinfo)) {
    Serial.println("Failed to obtain time");
    return;
  }

  char timeString[25];
  strftime(timeString, sizeof(timeString), "%Y-%m-%d %H:%M:%S", &timeinfo);

  String entryPath = "/sensor_data/" + String(millis());

  Database.set<float>(aClient, entryPath + "/vibration", vibration, processData, "set_vibration");
  Database.set<float>(aClient, entryPath + "/current", current, processData, "set_current");
  Database.set<float>(aClient, entryPath + "/temperature", temperature, processData, "set_temperature");

  // ✅ Store human-readable timestamp
  Database.set<String>(aClient, entryPath + "/time", timeString, processData, "set_time");
}

void setup() {
  Wire.begin(21, 22);
  Serial.begin(115200);
  Serial.print("Connecting to WiFi...");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    Serial.print(".");
    delay(300);
  }
  Serial.println("\nWiFi connected!");

  // Init NTP
  configTime(gmtOffset_sec, daylightOffset_sec, ntpServer);
  Serial.println("NTP time configured.");

  if (!mpu.begin()) {
    Serial.println("Failed to find MPU6050 sensor!");
    while (1) delay(10);
  }
  mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
  mpu.setFilterBandwidth(MPU6050_BAND_5_HZ);
  calibrateMPU6050();

  sensorOffsetCalibration();
  sensors.begin();

  ssl_client.setInsecure();
  ssl_client.setConnectionTimeout(1000);
  ssl_client.setHandshakeTimeout(5);
  initializeApp(aClient, app, getAuth(user_auth), processData, "authTask");
  app.getApp<RealtimeDatabase>(Database);
  Database.url(DATABASE_URL);
}

void loop() {
  app.loop();
  if (!app.ready()) return;
  unsigned long currentTime = millis();
  if (currentTime - lastSendTime >= sendInterval) {
    lastSendTime = currentTime;
    sensors_event_t a, g, temp_mpu;
    mpu.getEvent(&a, &g, &temp_mpu);

    // Acceleration magnitude
    float acc_x = a.acceleration.x - offsetX;
    float acc_y = a.acceleration.y - offsetY;
    float acc_z = a.acceleration.z - offsetZ;
    vibration = sqrt(acc_x * acc_x + acc_y * acc_y + acc_z * acc_z);

    float current = abs(readCurrent());
    sensors.requestTemperatures();
    float temperature = sensors.getTempCByIndex(0);

    Serial.printf("Vibration: %.3f m/s^2, Current: %.3f A, Temp: %.2f °C\n",
                  vibration, current, temperature);

    sendData(vibration, current, temperature);
    Serial.println("Data sent to Firebase.");
  }
}
