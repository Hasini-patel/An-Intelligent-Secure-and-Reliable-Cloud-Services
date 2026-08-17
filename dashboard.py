import streamlit as st
import pandas as pd
import plotly.express as px
import os

# --- Setup ---
st.set_page_config(page_title="TG-QANN Dashboard", layout="wide")
LOG_FILE = "data/audit_log.csv"

st.title("🛡️ TG-QANN Quantum Security Monitor")

# --- 1. Robust Data Loading ---
if not os.path.exists(LOG_FILE):
    st.error(f"File not found: {LOG_FILE}. Please run your data generator script first.")
    st.stop()

try:
    df = pd.read_csv(LOG_FILE)
    
    # Standardize column names (strip whitespace)
    df.columns = df.columns.str.strip()
    
    # Clean and standardize 'decision' values for color matching
    if 'decision' in df.columns:
        df['decision'] = df['decision'].astype(str).str.strip().str.upper()
    
    # Ensure timestamp is datetime
    if 'ts' in df.columns:
        df['ts'] = pd.to_datetime(df['ts'])
except Exception as e:
    st.error(f"Error reading CSV: {e}")
    st.stop()

# --- 2. Validation Check ---
required_columns = ['entity', 'score', 'decision', 'ts']
missing = [col for col in required_columns if col not in df.columns]

if missing:
    st.error(f"CSV is missing columns: {missing}. Check your generator script.")
    st.stop()

# --- 3. Sidebar Filters ---
st.sidebar.header("Navigation")
entities = df['entity'].unique().tolist()
selected_entities = st.sidebar.multiselect("Filter Entities", entities, default=entities)

# Filter Data
filtered_df = df[df['entity'].isin(selected_entities)]

if filtered_df.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# --- 4. Metrics ---
m1, m2, m3 = st.columns(3)
m1.metric("Total Events", len(filtered_df))
m2.metric("Avg Score", f"{filtered_df['score'].mean():.2f}")
m3.metric("Critical Alerts", len(filtered_df[filtered_df['decision'] == 'QUARANTINE']))

# --- 5. Visualizations ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Decision Breakdown")
    # RECTIFICATION: Used color_discrete_map instead of color_map
    fig_pie = px.pie(
        filtered_df, 
        names='decision', 
        color='decision',
        color_discrete_map={
            'ALLOW': '#27ae60', 
            'STEP_UP_AUTH': '#f39c12', 
            'QUARANTINE': '#c0392b'
        },
        hole=0.3
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with col2:
    st.subheader("Anomaly Timeline")
    fig_line = px.line(filtered_df, x='ts', y='score', color='entity')
    st.plotly_chart(fig_line, use_container_width=True)

# --- 6. Data Table ---
st.subheader("Recent Audit Logs")
st.dataframe(filtered_df.sort_values(by='ts', ascending=False), use_container_width=True)