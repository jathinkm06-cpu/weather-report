import matplotlib
import matplotlib.pyplot as plt

def temp_trend_fig(df, cities):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for c in cities:
        d = df[df["city"] == c].sort_values("date")
        ax.plot(d["date"], d["temp_mean"], label=c)
    ax.set_title("Daily mean temperature (historical)"); ax.set_ylabel("°C"); ax.legend(); ax.grid(alpha=.3)
    fig.autofmt_xdate(); fig.tight_layout(); return fig

def rain_trend_fig(df, cities):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for c in cities:
        d = df[df["city"] == c].sort_values("date")
        ax.plot(d["date"], d["rainfall_mm"].rolling(7, min_periods=1).mean(), label=c)
    ax.set_title("Rainfall, 7-day rolling average (historical)"); ax.set_ylabel("mm/day"); ax.legend(); ax.grid(alpha=.3)
    fig.autofmt_xdate(); fig.tight_layout(); return fig

def avg_temp_bar_fig(ranked):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar([r["city"] for r in ranked], [r["avg_temp"] for r in ranked], color="tab:orange")
    ax.set_title("Average temperature by city (ranked, merge sort)"); ax.set_ylabel("°C")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right"); fig.tight_layout(); return fig

def rain_bar_fig(stats):
    s = sorted(stats, key=lambda r: r["total_rain_mm"], reverse=True)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar([r["city"] for r in s], [r["total_rain_mm"] for r in s], color="tab:blue")
    ax.set_title("Total rainfall by city (historical period)"); ax.set_ylabel("mm")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right"); fig.tight_layout(); return fig
