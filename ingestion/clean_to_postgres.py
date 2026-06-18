import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("postgresql://postgres:root@localhost:5432/transport_db")

df = pd.read_sql("SELECT * FROM raw_transport", engine)


df = df.dropna(subset=["stop_ref", "expected_departure"])
df = df.drop_duplicates(subset=["stop_ref", "expected_departure"])
df["expected_departure"] = pd.to_datetime(df["expected_departure"])
df["departure_hour"] = df["expected_departure"].dt.hour 
df["departure_minute"] = df["expected_departure"].dt.minute
df["departure_second"] = df["expected_departure"].dt.second

df["is_delayed"] = df["status"] != "ON_TIME"

df.to_sql(
    "clean_transport",
    engine,
    if_exists="replace",
    index=False,
)