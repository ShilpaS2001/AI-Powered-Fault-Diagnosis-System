# AI-Powered Fault Diagnosis System for Industrial Equipment

## Project Overview

The AI-Powered Fault Diagnosis System is an IoT-based monitoring system designed to monitor industrial equipment conditions and identify abnormal operating conditions using sensor data and Machine Learning.

The system uses an ESP32 microcontroller to collect temperature, vibration and current measurements from sensors. The collected data is transmitted to Firebase Realtime Database through Wi-Fi. A Python-based Random Forest model is used for fault classification, and a Streamlit dashboard displays sensor readings and system status.

## Objectives

- Monitor industrial equipment parameters in real time.
- Measure temperature, vibration and current.
- Identify abnormal operating conditions.
- Store sensor data in Firebase Realtime Database.
- Apply Machine Learning for Normal/Faulty classification.
- Display sensor readings and fault status through a dashboard.

## Hardware Components

| Component | Purpose |
|---|---|
| ESP32 | Main microcontroller and Wi-Fi communication |
| MPU6050 | Measures acceleration for vibration monitoring |
| DS18B20 | Measures temperature |
| ACS712 | Measures electrical current |
| DC Motor | Used for prototype testing |

## Software and Technologies

- Embedded C/C++ (Arduino framework)
- ESP32
- Python
- Random Forest Classifier
- Scikit-learn
- SMOTE
- Firebase Realtime Database
- Streamlit
- Arduino IDE
- Git and GitHub

## System Architecture

```text
  MPU6050       DS18B20       ACS712
      |             |             |
      +-------------+-------------+
                    |
                  ESP32
                    |
                 Wi-Fi
                    |
          Firebase Realtime DB
                    |
             Python Application
                    |
           Random Forest Model
                    |
          Normal / Faulty Status
                    |
           Streamlit Dashboard
```

## Working Principle

1. The MPU6050, DS18B20 and ACS712 sensors collect vibration-related acceleration, temperature and current measurements.
2. The ESP32 reads the sensor values and performs basic calculations and calibration.
3. Sensor data is transmitted to Firebase Realtime Database through Wi-Fi.
4. Python retrieves the sensor data for processing and fault classification.
5. The Random Forest model classifies the operating condition as Normal or Faulty.
6. The Streamlit dashboard displays sensor readings, historical data and fault status.

## Sensor Connections

| Sensor | ESP32 Pin | Interface |
|---|---|---|
| MPU6050 SDA | GPIO 21 | I2C |
| MPU6050 SCL | GPIO 22 | I2C |
| DS18B20 DATA | GPIO 4 | One-Wire |
| ACS712 OUT | GPIO 32 | ADC |

*Note: Connect the sensors with suitable power and common ground. Use the appropriate pull-up resistor for the DS18B20 data line.*

## Machine Learning

The project uses a Random Forest Classifier for binary classification.

- Algorithm: Random Forest
- Number of estimators: 100
- Training and testing split: 70:30
- SMOTE: Used on the training data
- Input features: Temperature, vibration and current
- Output classes: Normal and Faulty

The initial model was developed using synthetic sensor data generated with threshold-based labels. Real industrial sensor datasets are required to evaluate its performance in practical industrial environments.

## Dashboard

The Streamlit dashboard provides:

- Live sensor readings from Firebase.
- Temperature monitoring.
- Vibration monitoring.
- Current monitoring.
- Normal/Faulty status.
- Historical sensor data visualization.

## Project Structure

```text
AI-Powered-Fault-Diagnosis-System/
│
├── fault_detection_code_backup/
│   ├── app.py
│   ├── randomdatapush.py
│   ├── requirements.txt
│   ├── random_forest_model.pkl
│   ├── alert_sound.mp3
│   │
│   ├── hardware/
│   │   ├── circuit_image.png
│   │   ├── fault_detection_main/
│   │   │   └── fault_detection_main.ino
│   │   └── sensortest/
│   │       └── sensortest.ino
│   │
│   └── modeltrain/
│       └── train_model.py
│
├── random_forest_model.pkl
├── .gitignore
└── README.md
```

## Future Enhancements

- Train and validate the model using real industrial sensor datasets.
- Improve fault classification using time-series Machine Learning techniques.
- Add automated alerts for abnormal conditions.
- Support monitoring of multiple industrial machines.
- Implement offline data storage when Wi-Fi connectivity is unavailable.
- Explore Edge AI for faster local fault detection.

## Conclusion

This project demonstrates the integration of embedded systems, IoT, cloud database communication and Machine Learning for industrial equipment condition monitoring. It provides a prototype approach for identifying abnormal operating conditions and displaying sensor information through a web dashboard.

## Author

**Shilpa S.**

B.E. – Electronics and Communication Engineering

GitHub: [ShilpaS2001](https://github.com/ShilpaS2001)
