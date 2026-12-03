"""Loading, cleaning, analysis (Pandas + NumPy), queue processing and live data."""
import numpy as np
import pandas as pd
import requests
from data_structures import Queue, CityRecords
from algorithms import merge_sort

DATA_FILE = "data/historical_weather.csv"
# Valid ranges for Indian cities (values outside are treated as invalid -> NaN -> filled)
VALID = {"temp_mean": (-5, 50), "temp_max": (-5, 55), "temp_min": (-10, 45),
         "rainfall_mm": (0, 1000), "humidity": (0, 100)}
CITY_COORDS = {
    "Delhi": (28.61, 77.21), "Mumbai": (19.08, 72.88), "Bengaluru": (12.97, 77.59),
    "Chennai": (13.08, 80.27), "Kolkata": (22.57, 88.36), "Hyderabad": (17.39, 78.49),
    "Ahmedabad": (23.02, 72.57), "Pune": (18.52, 73.86), "Jaipur": (26.91, 75.79),
    "Lucknow": (26.85, 80.95), "Bhopal": (23.26, 77.41), "Kochi": (9.93, 76.27)}

def load_data(path=DATA_FILE):
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df

def clean_data(df):
    """Returns (clean_df, report). Steps: drop duplicates/bad dates, enforce valid ranges,
    fill missing values (interpolate within city; rainfall gaps -> 0 only if no data nearby)."""
    report = {}
    df = df.drop_duplicates(subset=["date", "city"]).dropna(subset=["date", "city"]).copy()
    df["city"] = df["city"].str.strip().str.title()
    report["rows_after_dedup"] = len(df)
    bad = 0
    for col, (lo, hi) in VALID.items():
        df[col] = pd.to_numeric(df[col], errors="coerce")
        mask = (df[col] < lo) | (df[col] > hi)
        bad += int(mask.sum())
        df.loc[mask, col] = np.nan
    report["out_of_range_set_to_nan"] = bad
    report["missing_before_fill"] = int(df[list(VALID)].isna().sum().sum())
    df = df.sort_values(["city", "date"])
    for col in VALID:
        df[col] = df.groupby("city")[col].transform(
            lambda s: s.interpolate(limit_direction="both"))
        df[col] = df[col].fillna(df[col].median())   # city with no data at all
    report["missing_after_fill"] = int(df[list(VALID)].isna().sum().sum())
    return df.reset_index(drop=True), report

def validate_constraints(df, min_cities=10, min_days=30):
    days = df.groupby("city")["date"].nunique()
    return {"cities": int(days.size), "min_days_per_city": int(days.min()),
            "ok": bool(days.size >= min_cities and days.min() >= min_days)}

def process_with_queue(df):
    """Push every reading into a Queue (as if arriving), then dequeue each one,
    validate it and store it in per-city linked lists."""
    q = Queue()
    for rec in df.to_dict("records"):
        q.enqueue(rec)
    store = CityRecords()
    while not q.is_empty():
        store.add(q.dequeue())
    return store

def city_stats(store):
    """NumPy statistics from the linked lists: mean, std, variation (max-min) of temperature."""
    rows = []
    for ll in store.cities:
        recs = ll.to_list()
        t = np.array([r["temp_mean"] for r in recs], dtype=float)
        rain = np.array([r["rainfall_mm"] for r in recs], dtype=float)
        hum = np.array([r["humidity"] for r in recs], dtype=float)
        rows.append({"city": ll.city, "days": len(recs),
                     "avg_temp": round(float(np.mean(t)), 2),
                     "temp_std": round(float(np.std(t)), 2),
                     "temp_range": round(float(t.max() - t.min()), 2),
                     "total_rain_mm": round(float(rain.sum()), 1),
                     "avg_rain_mm": round(float(rain.mean()), 2),
                     "avg_humidity": round(float(hum.mean()), 1)})
    return rows

def rank_cities(stats, by="avg_temp", descending=True):
    return merge_sort(stats, key=lambda r: r[by], reverse=descending)

def fetch_live(city):
    """LIVE current weather from Open-Meteo forecast API (not historical)."""
    lat, lon = CITY_COORDS[city]
    r = requests.get("https://api.open-meteo.com/v1/forecast", params={
        "latitude": lat, "longitude": lon, "timezone": "Asia/Kolkata",
        "current": "temperature_2m,relative_humidity_2m,precipitation"}, timeout=15)
    r.raise_for_status()
    c = r.json()["current"]
    return {"city": city, "time": c["time"], "temp_c": c["temperature_2m"],
            "humidity": c["relative_humidity_2m"], "rain_mm": c["precipitation"],
            "source": "LIVE (Open-Meteo current)"}
