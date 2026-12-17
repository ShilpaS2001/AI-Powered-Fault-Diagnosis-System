import streamlit as st
import pandas as pd
import firebase_admin
from firebase_admin import credentials, db
import joblib
import numpy as np
import json
import os
import altair as alt
import time


st.set_page_config(page_title="AI Fault Diagnosis System", layout="wide")


st.markdown("""
<style>
body { background-color: #1e1f26 !important; font-family: 'Segoe UI', 'Arial', sans-serif !important; color: #e6e6e6 !important; }
h1 { font-size: 2.4rem !important; text-align: center; font-weight: 700; color: #25c295; margin-bottom: 1.5em; text-shadow: 0 0 12px rgba(37, 194, 149, 0.35); }
.stTabs [data-baseweb="tab"] { font-size: 1.1rem !important; padding: 0.6rem 1.2rem !important; background: #2a2c34 !important; color: #c8c8ca !important; border-radius: 8px 8px 0 0 !important; margin-right: 0.25rem !important; font-weight: 600 !important; border: 1px solid transparent; border-bottom: 3px solid transparent; transition: all 0.25s ease-in-out; }
.stTabs [aria-selected="true"] { background: linear-gradient(145deg,#25c295,#1a8a6e) !important; color: #1b1d23 !important; border-bottom: 3px solid #25c295 !important; box-shadow: 0 -3px 10px rgba(37, 194, 149, 0.25) inset; }
.stTabs [aria-selected="false"]:hover { background-color: #30323b !important; color: #25c295 !important; }
.section-header { font-size: 1.2rem; margin: 1.3rem 0 0.7rem 0; color: #25c295; font-weight: 600; text-transform: uppercase; letter-spacing: 1.2px; border-left: 4px solid #25c295; padding-left: 10px; }
.status-card { margin: 2em auto 1.3em auto; padding: 1.2rem 2rem; border-radius: 0.9rem; font-size: 1.7rem; font-weight: 700; text-align: center; border: 2px solid #25c295aa; background: #22242b; color: #25c295; max-width: 16em; box-shadow: 0 0 18px rgba(37, 194, 149, 0.18); transition: transform 0.2s ease-in-out; }
.status-card:hover { transform: scale(1.03); }
.status-card.faulty { color: #d14b4b; border-color: #d14b4b; background: #2a1f22; box-shadow: 0 0 20px rgba(209, 75, 75, 0.3); }
.stDataFrameContainer { border-radius: 0.6rem !important; overflow: hidden !important; box-shadow: 0 0 10px rgba(0,0,0,0.25); }
.stDownloadButton button { background: linear-gradient(145deg, #25c295, #1a8a6e) !important; color: #1b1d23 !important; font-weight: 600; font-size: 1rem; border-radius: 0.5rem; border: none; padding: 0.5rem 1.4rem; transition: all 0.25s ease-in-out; }
.stDownloadButton button:hover { background: linear-gradient(145deg, #2cd6a3, #1eb384) !important; box-shadow: 0 0 12px rgba(37, 194, 149, 0.35); }
div[data-testid="stAlert"] { background: #292b34 !important; color: #f2dada !important; border-left: 5px solid #e57373 !important; border-radius: 0.5rem; padding: 0.8rem 1rem !important; font-weight: 500; }
</style>
""", unsafe_allow_html=True)

# Firebase initialization
cred_dict = json.loads(os.environ["FIREBASE_CREDENTIALS"])
cred = credentials.Certificate(cred_dict)
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {'databaseURL': os.environ["firebase_key.json"]})
sensor_ref = db.reference('sensor_data')

# Load ML model
model = joblib.load('random_forest_model.pkl')

st.markdown("<h1>AI-Powered Fault Diagnosis System Dashboard</h1>", unsafe_allow_html=True)
tabs = st.tabs(["Fault Status", "Historical Data", "Sensor Plots"])

# --- Helper functions ---
def preprocess_features(entry):
    return pd.DataFrame([{
        "temperature": entry.get("temperature", 0),
        "vibration": entry.get("vibration", 0),
        "current": entry.get("current", 0)
    }])

def fetch_firebase_data():
    data_snapshot = sensor_ref.get()
    data_list = []
    if data_snapshot:
        for key in sorted(data_snapshot.keys()):
            entry = data_snapshot[key]
            entry['Timestamp'] = entry.get('time', key)
            prediction = model.predict(preprocess_features(entry))[0]
            entry['Fault_Status'] = "Faulty" if prediction == 1 else "Normal"
            data_list.append(entry)
    return data_list

# --- Fetch latest data ---
data_list = fetch_firebase_data()

# --- Historical Data Tab ---
with tabs[1]:
    st.markdown('<div class="section-header">Historical Data (Last 1000)</div>', unsafe_allow_html=True)
    df_hist = None
    if data_list:
        latest_entries = data_list[-1000:]
        df_hist = pd.DataFrame(latest_entries)
        df_hist["Timestamp"] = pd.to_datetime(df_hist["Timestamp"], errors="coerce", infer_datetime_format=True)
        df_hist["Timestamp"] = df_hist["Timestamp"].fillna(df_hist["Timestamp"].astype(str))
        df_hist = df_hist.sort_values("Timestamp").reset_index(drop=True)
        columns_order = ["Timestamp", "temperature", "vibration", "current", "Fault_Status"]
        df_hist = df_hist[[col for col in columns_order if col in df_hist.columns]]
        st.dataframe(df_hist, use_container_width=True, hide_index=True)
    else:
        st.info("No historical data available.")

# --- Fault Status Tab ---
with tabs[0]:
    st.markdown('<div class="section-header">Current Fault Status</div>', unsafe_allow_html=True)
    if df_hist is not None and not df_hist.empty:
        latest_entry = df_hist.iloc[-1]
        status = latest_entry["Fault_Status"]
        st.markdown(f"""<div class="status-card {'faulty' if status=='Faulty' else ''}">Status: {status}</div>""", unsafe_allow_html=True)
        if status == "Faulty":
            st.error("Fault Detected! Immediate attention required.")
    else:
        st.info("No data available.")


# --- Sensor Plots Tab ---
with tabs[2]:
    st.markdown('<div class="section-header">Live Sensor Plots (Last 1000)</div>', unsafe_allow_html=True)

    if df_hist is not None and not df_hist.empty:
        # Use only last 1000 entries for plotting
        df_plot = df_hist.tail(1000).reset_index(drop=True)

        def create_chart(y_col, title, color):
            base = alt.Chart(df_plot).mark_line(point=True, color=color).encode(
                x=alt.X("Timestamp:T", title="Time"),
                y=alt.Y(f"{y_col}:Q", title=title),
                tooltip=["Timestamp", y_col]
            )
            return base.properties(
                width=600,
                height=400,
                title=title
            ).interactive()

        st.altair_chart(create_chart("temperature", "Temperature (°C)", "orange"), use_container_width=True)
        st.altair_chart(create_chart("vibration", "Vibration (m/s²)", "lightblue"), use_container_width=True)
        st.altair_chart(create_chart("current", "Current (A)", "lightgreen"), use_container_width=True)

    else:
        st.info("No sensor data available to plot.")
# --- Optional: Manual Clear Button (for admin/debugging) ---
with st.sidebar:
    st.markdown("### ⚙️ Admin Tools")
    if st.button("🧹 Clear All Firebase Data"):
        try:
            sensor_ref.delete()
            st.success("All sensor data cleared from Firebase.")
            st.rerun()
        except Exception as e:
            st.error(f"Failed to clear data: {e}")


#  Smooth auto-refresh without flicker
time.sleep(5)
st.rerun()

