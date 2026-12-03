"""Command-line run: prints all expected outputs and saves charts to outputs/."""
import matplotlib; matplotlib.use("Agg")
import pandas as pd
from weather_core import *
from algorithms import linear_search
import plots

def main():
    raw = load_data()
    df, rep = clean_data(raw)
    print("HISTORICAL DATA (Open-Meteo archive, 1 Jun - 31 Aug 2024)")
    print("Cleaning report:", rep)
    print("Constraint check:", validate_constraints(df))
    store = process_with_queue(df)
    stats = city_stats(store)
    ranked = rank_cities(stats, "avg_temp", True)

    print("\n== City-wise average temperatures (hottest -> coolest) ==")
    print(pd.DataFrame(ranked)[["city", "avg_temp", "temp_std", "temp_range"]].to_string(index=False))
    print(f"\nHighest: {ranked[0]['city']} ({ranked[0]['avg_temp']} C)")
    print(f"Lowest : {ranked[-1]['city']} ({ranked[-1]['avg_temp']} C)")
    print("\n== Rainfall comparison ==")
    print(pd.DataFrame(rank_cities(stats, 'total_rain_mm'))[["city", "total_rain_mm", "avg_rain_mm"]].to_string(index=False))

    i = linear_search(store.cities, "pune", key=lambda ll: ll.city)
    print(f"\nLinear search for 'pune' -> index {i}, {len(store.cities[i])} records")

    cities = [r["city"] for r in ranked]
    import os

# Create outputs folder if it doesn't exist
    os.makedirs("outputs", exist_ok=True)
    plots.temp_trend_fig(df, cities[:3] + cities[-2:]).savefig("outputs/temperature_trends.png", dpi=120)
    plots.rain_trend_fig(df, cities[:3] + cities[-2:]).savefig("outputs/rainfall_trends.png", dpi=120)
    plots.avg_temp_bar_fig(ranked).savefig("outputs/avg_temperature_by_city.png", dpi=120)
    plots.rain_bar_fig(stats).savefig("outputs/rainfall_comparison.png", dpi=120)
    pd.DataFrame(stats).to_csv("outputs/city_stats.csv", index=False)
    print("\nCharts and city_stats.csv saved in outputs/")
    try:
        print("\nLIVE now:", fetch_live("Pune"))
    except Exception as e:
        print("\n(Live data skipped, no internet:", e, ")")

if __name__ == "__main__":
    main()
