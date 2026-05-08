"""
ETL Pipeline - Weather Data
Source: Open-Meteo API (https://open-meteo.com)
Description: End-to-end ETL pipeline that extracts, transforms, and loads weather data for major Mexican cities using a public REST API.
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import os

# ─────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────

CITIES = {
    "Queretaro": {"latitude": 20.5888, "longitude": -100.3899},
    "CDMX": {"latitude": 19.4326, "longitude": -99.1332},
    "Monterrey": {"latitude": 25.6866, "longitude": -100.3161},
    "Guadalajara": {"latitude": 20.6597, "longitude": -103.3496}
}

END_DATE = datetime.today().strftime("%Y-%m-%d")
START_DATE = (datetime.today() - timedelta(days=7)).strftime("%Y-%m-%d")


# ─────────────────────────────────────────
# EXTRACT
# ─────────────────────────────────────────

def extract(city_name: str, lat: float, lon: float) -> dict:
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}"
        f"&longitude={lon}"
        f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max"
        f"&timezone=America%2FMexico_City"
        f"&start_date={START_DATE}"
        f"&end_date={END_DATE}"
    )
    print(f"  [EXTRACT] Requesting data of {city_name}...")
    response = requests.get(url) #, headers=headers)
    if response.status_code != 200:
        raise Exception(f"API Error: {response.status_code}")
    return response.json()


# ─────────────────────────────────────────
# TRANSFORM
# ─────────────────────────────────────────

def transform(raw_data: dict, city_name: str) -> pd.DataFrame:
    print(f"  [TRANSFORM] Processing data of {city_name}...")
    daily = raw_data["daily"]
    df = pd.DataFrame({
        "date":            daily["time"],
        "city":            city_name,
        "temp_max_c":      daily["temperature_2m_max"],
        "temp_min_c":      daily["temperature_2m_min"],
        "precipitation_mm": daily["precipitation_sum"],
        "wind_max_kmh":    daily["wind_speed_10m_max"],
    })
    df["temp_avg_c"] =     (df["temp_max_c"] + df["temp_min_c"]) / 2
    df["temp_range_c"] =   df["temp_max_c"] - df["temp_min_c"]
    df["rainy_day"] =      df["precipitation_mm"] > 1.0
    df["date"] =           pd.to_datetime(df["date"])
    df["rainy_day"] =      df["rainy_day"].astype(bool)
    numeric_cols = ["temp_max_c", "temp_min_c", "temp_avg_c", "temp_range_c", "precipitation_mm", "wind_max_kmh"]
    df[numeric_cols] = df[numeric_cols].round(2)
    return df


# ─────────────────────────────────────────
# LOAD
# ─────────────────────────────────────────

def load(df: pd.DataFrame, filename: str):
    os.makedirs("data/processed", exist_ok=True)
    filepath = f"data/processed/{filename}"
    df.to_csv(filepath, index=False)
    print(f"  [LOAD] File saved: {filepath}")


# ─────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────

def print_summary(df: pd.DataFrame):
    print("\n" + "="*50)
    print("📊 PIPELINE SUMMARY")
    print("="*50)
    print(f"Period: {START_DATE}  →  {END_DATE}")
    print(f"Cities: {', '.join(df["city"].unique())}")
    print(f"Rows: {len(df)}")
    print(f"Rainy days: {df["rainy_day"].sum()} / {len(df)} total records")
    print("\n 📍 Average temperature per city (°C):")
    summary = (df.groupby("city")["temp_avg_c"]
               .mean().round(1)
               .sort_values(ascending=False))
    print(summary.to_string())
    print("="*50)


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────

def run_pipeline():
    print("\n🚀 Initiating ETL Pipeline - Weather Data")
    print(f"  Period: {START_DATE} -> {END_DATE}\n")
    all_dataframes = []
    for city_name, coords in CITIES.items():
        try:
            raw = extract(city_name, coords["latitude"], coords["longitude"])
            clean = transform(raw, city_name)
            all_dataframes.append(clean)
        except Exception as e:
            print(f"  ⚠️  Error with {city_name}: {e}")
    final_df = pd.concat(all_dataframes, ignore_index=True)
    timestamp = datetime.today().strftime("%Y%m%d")
    load(final_df, f"weather_mexico_{timestamp}.csv")
    print_summary(final_df)
    print("\n✅ Pipeline finished successfully.\n")


if __name__ == "__main__":
    run_pipeline()