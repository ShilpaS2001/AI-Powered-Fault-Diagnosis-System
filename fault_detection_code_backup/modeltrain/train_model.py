import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from imblearn.over_sampling import SMOTE
import joblib

np.random.seed(42)

data_size = 5000
temperature = np.random.uniform(0, 80, data_size)
vibration = np.random.uniform(0, 10, data_size)  # Reduced max vibration for balance
current = np.random.uniform(0, 10, data_size)    # Reduced max current for balance

# Adjusted fault rule for better class balance:
# Fault if temperature > 60 or vibration > 4 or current > 7
fault = ((temperature > 33) | (vibration > 1.0) | (current > 1.5)).astype(int)

df = pd.DataFrame({
    "temperature": temperature,
    "vibration": vibration,
    "current": current,
    "fault": fault
})

# Check original class distribution
print("Original class distribution:\n", df['fault'].value_counts())

X = df[["temperature", "vibration", "current"]]
y = df["fault"]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

# Apply SMOTE to balance training data
sm = SMOTE(random_state=42)
X_train_res, y_train_res = sm.fit_resample(X_train, y_train)

# Check balanced class distribution
print("Balanced training class distribution:\n", pd.Series(y_train_res).value_counts())

# Train Random Forest on balanced data
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train_res, y_train_res)

# Predict and evaluate
y_pred = model.predict(X_test)
print(classification_report(y_test, y_pred))

# Save model
joblib.dump(model, "random_forest_model.pkl")
print("Model saved as random_forest_model.pkl")
