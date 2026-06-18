import pandas as pd
import streamlit as st
from sqlalchemy import create_engine

DATABASE_URL = "postgresql://postgres:root@localhost:5432/transport_db"

st.set_page_config(page_title="Transport IDF", layout="wide")
st.title("Transport Ile-de-France — Dashboard")

engine = create_engine(DATABASE_URL)
df = pd.read_sql("SELECT * FROM clean_transport", engine)

# --- KPIs (chiffres cles en haut) ---
total = len(df)
delayed = int(df["is_delayed"].sum())
on_time_rate = round((1 - delayed / total) * 100, 1) if total else 0

col1, col2, col3 = st.columns(3)
col1.metric("Passages", total)
col2.metric("Retards", delayed)
col3.metric("A l'heure", f"{on_time_rate} %")

st.divider()

# --- Graphique 1 : retards par ligne ---
st.subheader("Retards par ligne")
delays_by_line = df.groupby("line_name")["is_delayed"].sum().sort_values(ascending=False)
st.bar_chart(delays_by_line)

# --- Graphique 2 : passages par heure (heures de pointe) ---
st.subheader("Passages par heure")
passages_by_hour = df.groupby("departure_hour").size()
st.bar_chart(passages_by_hour)

# --- Tableau detail ---
st.subheader("Donnees")
st.dataframe(df, use_container_width=True)
