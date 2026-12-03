"""Download HISTORICAL daily weather for Indian cities (Open-Meteo archive API, free, no key)
and save to data/historical_weather.csv. Run once: python fetch_data.py"""
import requests, pandas as pd

CITIES = {
    "Delhi": (28.61, 77.21), "Mumbai": (19.08, 72.88), "Bengaluru": (12.97, 77.59),
    "Chennai": (13.08, 80.27), "Kolkata": (22.57, 88.36), "Hyderabad": (17.39, 78.49),
    "Ahmedabad": (23.02, 72.57), "Pune": (18.52, 73.86), "Jaipur": (26.91, 75.79),
    "Lucknow": (26.85, 80.95), "Bhopal": (23.26, 77.41), "Kochi": (9.93, 76.27),
}
START, END = "2024-06-01", "2024-08-31"   # 92 days per city

def main():
    frames = []
    for city, (lat, lon) in CITIES.items():
        r = requests.get("https://archive-api.open-meteo.com/v1/archive", params={
            "latitude": lat, "longitude": lon, "start_date": START, "end_date": END,
            "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum,relative_humidity_2m_mean",
            "timezone": "Asia/Kolkata"}, timeout=30)
        r.raise_for_status()
        d = pd.DataFrame(r.json()["daily"])
        d.columns = ["date", "temp_mean", "temp_max", "temp_min", "rainfall_mm", "humidity"]
        d.insert(1, "city", city)
        frames.append(d)
    pd.concat(frames).to_csv("data/historical_weather.csv", index=False)
    print("saved data/historical_weather.csv")

if __name__ == "__main__":
    main()
