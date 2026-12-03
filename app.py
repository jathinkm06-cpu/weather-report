"""Weather-style Streamlit dashboard. Run: streamlit run app.py"""
import pandas as pd
import requests
import streamlit as st
import plotly.graph_objects as go
from weather_core import *
from algorithms import linear_search_records

st.set_page_config(page_title="Indian Weather Analytics", page_icon="🌦️", layout="wide")

# ---------- look and feel ----------
st.markdown("""
<style>
.stApp {background: linear-gradient(160deg,#0f2027 0%,#203a43 45%,#2c5364 100%); color:#eef6ff;}
h1,h2,h3,h4,p,label,span,div {color:#eef6ff;}
[data-testid="stHeader"] {background: transparent;}
.hero {background: rgba(255,255,255,.16); backdrop-filter: blur(10px); border:1px solid rgba(255,255,255,.3); border-radius:24px; padding:28px 32px;
       box-shadow:0 10px 30px rgba(0,0,0,.35); display:flex; justify-content:space-between; align-items:center;}
.hero .temp {font-size:84px; font-weight:700; line-height:1; color:#fff;}
.hero .city {font-size:28px; font-weight:600; color:#fff;}
.hero .desc {font-size:18px; color:#e6f7ff;}
.hero .icon {font-size:96px;}
.card {background: rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.18); backdrop-filter: blur(8px);
       border-radius:18px; padding:16px 18px; text-align:center; box-shadow:0 6px 18px rgba(0,0,0,.25);}
.card .v {font-size:28px; font-weight:700; color:#fff;}
.card .l {font-size:13px; opacity:.8; letter-spacing:.5px; text-transform:uppercase;}
.badge {display:inline-block; padding:4px 12px; border-radius:999px; font-size:12px; font-weight:600; margin-bottom:8px;}
.live {background:#ff4d4f; color:#fff;} .hist {background:#ffc53d; color:#222;}
.fc {background: rgba(255,255,255,.10); border-radius:16px; padding:10px 6px; text-align:center; min-width:84px;}
.fc .t {font-size:12px; opacity:.8;} .fc .i {font-size:26px;} .fc .d {font-weight:700;}
button[role="tab"] p {font-size:16px; font-weight:600;}
</style>
""", unsafe_allow_html=True)

def style(fig, title="", h=420):
    fig.update_layout(title=title, height=h, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(255,255,255,0.04)", hovermode="x unified",
                      margin=dict(l=10, r=10, t=50, b=10), legend=dict(orientation="h", y=-0.2),
                      hoverlabel=dict(bgcolor="#0b1d2a", font_size=13))
    return fig


import random

def scene_html(code, is_day):
    """Animated weather background (pure CSS). Fixed behind the whole app."""
    code = int(code); rnd = random.Random(code)
    rainy = code in (51,53,55,61,63,65,80,81,82,95,96,99)
    snowy = code in (71,73,75,77,85,86)
    storm = code in (95,96,99)
    cloudy = code in (2,3,45,48) or rainy or snowy
    heavy = code in (3,45,48,63,65,81,82,95,96,99)
    if not is_day:
        sky = "#05070f 0%,#0b1230 55%,#1b2a52 100%"
    elif storm: sky = "#232a35 0%,#3a4556 60%,#56637a 100%"
    elif rainy or heavy: sky = "#4b5a6b 0%,#6c7d8f 60%,#8fa0b0 100%"
    elif snowy: sky = "#8fa6bd 0%,#b7c8d8 60%,#dde7f0 100%"
    elif cloudy: sky = "#3f78b5 0%,#6fa3d4 60%,#a7c9e8 100%"
    else: sky = "#1e6fd9 0%,#4aa3f0 55%,#9fd4ff 100%"
    h = []
    if not is_day and not heavy:
        for _ in range(70):
            h.append(f'<i class="star" style="left:{rnd.uniform(0,100):.1f}%;top:{rnd.uniform(0,60):.1f}%;animation-delay:{rnd.uniform(0,4):.1f}s;width:{rnd.choice([2,2,3])}px;height:{rnd.choice([2,2,3])}px"></i>')
        h.append('<div class="moon"></div>')
    if is_day and not heavy and not rainy and not snowy:
        h.append('<div class="sun"></div>')
    if cloudy:
        n = 7 if heavy else 4
        for k in range(n):
            w = rnd.randint(220,420); top = rnd.randint(2,38)
            col = "rgba(70,80,95,.85)" if (heavy or storm) else ("rgba(255,255,255,.80)" if is_day else "rgba(150,160,190,.45)")
            dur = rnd.randint(55,110)
            h.append(f'<div class="cloud" style="top:{top}%;width:{w}px;height:{w//3}px;background:{col};animation-duration:{dur}s;animation-delay:-{rnd.randint(0,dur)}s"></div>')
    if rainy:
        for _ in range(130 if heavy else 70):
            h.append(f'<i class="drop" style="left:{rnd.uniform(0,100):.1f}%;animation-duration:{rnd.uniform(.5,.9):.2f}s;animation-delay:-{rnd.uniform(0,2):.2f}s"></i>')
    if snowy:
        for _ in range(90):
            sz = rnd.randint(4,9)
            h.append(f'<i class="flake" style="left:{rnd.uniform(0,100):.1f}%;width:{sz}px;height:{sz}px;animation-duration:{rnd.uniform(5,11):.1f}s;animation-delay:-{rnd.uniform(0,10):.1f}s"></i>')
    if storm:
        h.append('<div class="bolt"></div>')
    css = """<style>
.stApp{background:linear-gradient(180deg,%s)!important;}
[data-testid="stMain"],[data-testid="stMainBlockContainer"],.block-container{position:relative;z-index:2;}
.scene{position:fixed;inset:0;z-index:1;overflow:hidden;pointer-events:none;}
.sun{position:absolute;top:6%%;right:10%%;width:150px;height:150px;border-radius:50%%;
 background:radial-gradient(circle,#fff7c2 0%%,#ffd54a 45%%,rgba(255,200,60,0) 72%%);animation:glow 4s ease-in-out infinite;}
@keyframes glow{0%%,100%%{transform:scale(1);opacity:.9;box-shadow:0 0 90px 40px rgba(255,214,90,.45)}50%%{transform:scale(1.12);opacity:1;box-shadow:0 0 140px 70px rgba(255,214,90,.6)}}
.moon{position:absolute;top:8%%;right:12%%;width:90px;height:90px;border-radius:50%%;background:#f4f1de;box-shadow:0 0 60px 20px rgba(244,241,222,.35),inset -18px -6px 0 0 #d9d5bd;}
.star{position:absolute;background:#fff;border-radius:50%%;animation:tw 3s ease-in-out infinite;}
@keyframes tw{0%%,100%%{opacity:.2}50%%{opacity:1}}
.cloud{position:absolute;left:-30%%;border-radius:999px;filter:blur(18px);animation:drift linear infinite;}
@keyframes drift{from{transform:translateX(0)}to{transform:translateX(160vw)}}
.drop{position:absolute;top:-8%%;width:2px;height:70px;background:linear-gradient(transparent,rgba(190,225,255,.75));animation:fall linear infinite;transform:rotate(12deg);}
@keyframes fall{to{transform:translate(-90px,115vh) rotate(12deg)}}
.flake{position:absolute;top:-5%%;background:#fff;border-radius:50%%;opacity:.85;animation:snow linear infinite;}
@keyframes snow{0%%{transform:translate(0,0)}50%%{transform:translate(30px,55vh)}100%%{transform:translate(-20px,108vh)}}
.bolt{position:absolute;inset:0;background:#fff;opacity:0;animation:flash 7s infinite;}
@keyframes flash{0%%,90%%,94%%,100%%{opacity:0}91%%{opacity:.75}92%%{opacity:.1}93%%{opacity:.6}}
</style>""" % sky
    return css + '<div class="scene">' + "".join(h) + '</div>'

def card(col, label, value):
    col.markdown(f'<div class="card"><div class="v">{value}</div><div class="l">{label}</div></div>', unsafe_allow_html=True)

WMO = {0:("Clear sky","☀️"),1:("Mostly clear","🌤️"),2:("Partly cloudy","⛅"),3:("Overcast","☁️"),45:("Fog","🌫️"),48:("Fog","🌫️"),
       51:("Light drizzle","🌦️"),53:("Drizzle","🌦️"),55:("Heavy drizzle","🌧️"),61:("Light rain","🌦️"),63:("Rain","🌧️"),
       65:("Heavy rain","🌧️"),80:("Rain showers","🌦️"),81:("Rain showers","🌧️"),82:("Violent showers","⛈️"),
       95:("Thunderstorm","⛈️"),96:("Thunderstorm, hail","⛈️"),99:("Thunderstorm, hail","⛈️")}
def wmo(code): return WMO.get(int(code), ("Unknown","🌡️"))

@st.cache_data(ttl=600)
def fetch_live_full(lat, lon):
    r = requests.get("https://api.open-meteo.com/v1/forecast", params={
        "latitude": lat, "longitude": lon, "timezone": "auto", "forecast_days": 3,
        "current": "is_day,temperature_2m,relative_humidity_2m,precipitation,apparent_temperature,weather_code,wind_speed_10m",
        "hourly": "temperature_2m,precipitation,relative_humidity_2m,weather_code"}, timeout=20)
    r.raise_for_status()
    return r.json()

@st.cache_data(ttl=3600)
def geocode(q):
    r = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                     params={"name": q, "count": 10, "language": "en", "format": "json"}, timeout=15)
    r.raise_for_status()
    return r.json().get("results", [])

@st.cache_data(ttl=3600)
def fetch_archive(lat, lon, start, end):
    r = requests.get("https://archive-api.open-meteo.com/v1/archive", params={
        "latitude": lat, "longitude": lon, "start_date": start, "end_date": end, "timezone": "auto",
        "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum"}, timeout=30)
    r.raise_for_status()
    return pd.DataFrame(r.json()["daily"])

def place_picker(key, default):
    """Search ANY place in the world. Returns (label, lat, lon) or None."""
    q = st.text_input("Search any city or town in the world", default, key=key + "q",
                      placeholder="e.g. Tokyo, London, Mysuru, New York")
    try:
        res = geocode(q) if q.strip() else []
    except Exception as ex:
        st.error(f"Search failed (check internet): {ex}"); return None
    if not res:
        st.warning("No place found. Try another spelling."); return None
    lab = lambda r: ", ".join(x for x in [r["name"], r.get("admin1"), r.get("country")] if x)
    pick = st.selectbox("Pick the match", range(len(res)), format_func=lambda i: lab(res[i]), key=key + "p")
    r = res[pick]
    return lab(r), r["latitude"], r["longitude"]

@st.cache_data
def prepare():
    df, rep = clean_data(load_data())
    store = process_with_queue(df)
    return df, rep, city_stats(store)

df, rep, stats = prepare()
ranked = rank_cities(stats, "avg_temp", True)
chk = validate_constraints(df)
all_cities = [r["city"] for r in ranked]

st.markdown("# 🌦️ Indian Weather Monitoring & Climate Analytics")
tab_live, tab_hist, tab_cmp, tab_world, tab_map = st.tabs(["🌤️ Live weather (world)", "📊 Historical overview", "🔍 City comparison", "🌍 History anywhere", "🗺️ India map"])

# ---------- LIVE ----------
with tab_live:
    st.markdown('<span class="badge live">● LIVE DATA</span> Any place in the world: current conditions and 3-day hourly forecast (Open-Meteo), shown in the local time of that place. Separate from the historical dataset.', unsafe_allow_html=True)
    pl = place_picker("live", "Bengaluru")
    city = pl[0] if pl else ""
    try:
        if not pl: raise ValueError("pick a place first")
        d = fetch_live_full(pl[1], pl[2])
        c = d["current"]; desc, icon = wmo(c["weather_code"])
        st.markdown(scene_html(c["weather_code"], c.get("is_day", 1)), unsafe_allow_html=True)
        st.markdown(f'''<div class="hero"><div><div class="city">📍 {city}</div>
            <div class="temp">{c["temperature_2m"]:.0f}°C</div>
            <div class="desc">{desc} · feels like {c["apparent_temperature"]:.0f}°C</div>
            <div class="desc">Updated {c["time"].replace("T"," ")} local time</div></div><div class="icon">{icon}</div></div>''', unsafe_allow_html=True)
        st.write("")
        a, b, e, f = st.columns(4)
        card(a, "Humidity", f'{c["relative_humidity_2m"]}%'); card(b, "Rain now", f'{c["precipitation"]} mm')
        card(e, "Wind", f'{c["wind_speed_10m"]} km/h'); card(f, "Feels like", f'{c["apparent_temperature"]:.0f}°C')
        h = pd.DataFrame(d["hourly"]); h["time"] = pd.to_datetime(h["time"])
        now = pd.Timestamp(c["time"])
        nxt = h[h["time"] >= now].head(8)
        st.markdown("#### Next hours")
        cols = st.columns(8)
        for col, (_, r) in zip(cols, nxt.iterrows()):
            ic = wmo(r["weather_code"])[1]
            col.markdown(f'<div class="fc"><div class="t">{r["time"].strftime("%I %p")}</div><div class="i">{ic}</div><div class="d">{r["temperature_2m"]:.0f}°</div></div>', unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_bar(x=h["time"], y=h["precipitation"], name="Rain (mm)", yaxis="y2", marker_color="rgba(79,172,254,.6)",
                    hovertemplate="%{y} mm")
        fig.add_scatter(x=h["time"], y=h["temperature_2m"], name="Temperature (°C)", mode="lines+markers",
                        line=dict(color="#ffb347", width=3, shape="spline"), fill="tozeroy", fillcolor="rgba(255,179,71,.12)",
                        hovertemplate="%{y} °C")
        fig.add_scatter(x=h["time"], y=h["relative_humidity_2m"], name="Humidity (%)", mode="lines", visible="legendonly",
                        line=dict(color="#7ee8fa"), hovertemplate="%{y} %")
        fig.add_vline(x=now, line_dash="dot", line_color="white", opacity=.6)
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="Rain mm"), yaxis=dict(title="°C"),
                          xaxis=dict(rangeslider=dict(visible=True), tickformat="%d %b\n%I:%M %p"))
        style(fig, f"Hourly forecast, {city} (hover for date and time)", 480)
        st.plotly_chart(fig, width="stretch")
    except Exception as ex:
        st.error(f"Could not fetch live data (check internet): {ex}")

# ---------- HISTORICAL ----------
with tab_hist:
    st.markdown('<span class="badge hist">HISTORICAL</span> Open-Meteo archive, 1 Jun to 31 Aug 2024. Not live.', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    wettest = max(stats, key=lambda r: r["total_rain_mm"])
    card(c1, "🔥 Hottest city", f"{ranked[0]['city']} · {ranked[0]['avg_temp']}°C")
    card(c2, "❄️ Coolest city", f"{ranked[-1]['city']} · {ranked[-1]['avg_temp']}°C")
    card(c3, "🌧️ Wettest city", f"{wettest['city']} · {wettest['total_rain_mm']} mm")
    st.caption(f"{chk['cities']} cities, at least {chk['min_days_per_city']} days each. Cleaning: {rep}")
    fig = go.Figure(go.Bar(x=[r["city"] for r in ranked], y=[r["avg_temp"] for r in ranked],
                           marker=dict(color=[r["avg_temp"] for r in ranked], colorscale="Turbo", showscale=True, colorbar=dict(title="°C")),
                           hovertemplate="%{x}<br>Avg %{y} °C<extra></extra>"))
    st.plotly_chart(style(fig, "City-wise average temperature (merge-sort ranked)").update_layout(hovermode="closest"), width="stretch")
    fig = go.Figure(go.Bar(x=[r["city"] for r in stats], y=[r["total_rain_mm"] for r in stats], marker_color="#4facfe",
                           hovertemplate="%{x}<br>%{y} mm total<extra></extra>"))
    st.plotly_chart(style(fig, "Total rainfall, Jun to Aug 2024").update_layout(hovermode="closest"), width="stretch")
    with st.expander("Ranked table"):
        st.dataframe(pd.DataFrame(ranked), width="stretch")

# ---------- COMPARE ----------
with tab_cmp:
    st.markdown('<span class="badge hist">HISTORICAL</span> Daily data. Hover or click a point to see its date and value.', unsafe_allow_html=True)
    q = st.text_input("Search a city (linear search)")
    if q:
        recs = linear_search_records(df.to_dict("records"), q)
        st.write(f"{len(recs)} records found for '{q}'" if recs else "City not found")
        if recs:
            st.dataframe(pd.DataFrame(recs).tail(10))
    sel = st.multiselect("Select cities to compare", all_cities, default=all_cities[:3])
    dr = st.date_input("Date range", (df["date"].min().date(), df["date"].max().date()))
    if sel and len(dr) == 2:
        sub = df[(df["date"] >= pd.Timestamp(dr[0])) & (df["date"] <= pd.Timestamp(dr[1])) & df["city"].isin(sel)]
        fig = go.Figure()
        for cty in sel:
            s = sub[sub["city"] == cty]
            fig.add_scatter(x=s["date"], y=s["temp_mean"], name=cty, mode="lines+markers", marker=dict(size=4),
                            line=dict(shape="spline", width=2.5),
                            customdata=s[["temp_max", "temp_min", "humidity"]],
                            hovertemplate="%{y} °C (max %{customdata[0]}, min %{customdata[1]})<br>Humidity %{customdata[2]}%<extra>" + cty + "</extra>")
        fig.update_layout(xaxis=dict(rangeslider=dict(visible=True), tickformat="%a %d %b %Y"), yaxis_title="°C")
        st.plotly_chart(style(fig, "Daily mean temperature", 480), width="stretch")
        fig = go.Figure()
        for cty in sel:
            s = sub[sub["city"] == cty]
            fig.add_bar(x=s["date"], y=s["rainfall_mm"], name=cty, hovertemplate="%{y} mm<extra>" + cty + "</extra>")
        fig.update_layout(barmode="group", xaxis=dict(tickformat="%a %d %b %Y"), yaxis_title="mm")
        st.plotly_chart(style(fig, "Daily rainfall"), width="stretch")
        st.dataframe(sub.groupby("city")[["temp_mean", "rainfall_mm", "humidity"]].mean().round(2))

# ---------- HISTORY ANYWHERE ----------
with tab_world:
    st.markdown('<span class="badge hist">HISTORICAL</span> Daily history for any place in the world (Open-Meteo archive).', unsafe_allow_html=True)
    pw = place_picker("world", "London")
    import datetime as _dt
    today = _dt.date.today()
    rng = st.date_input("Date range", (today - _dt.timedelta(days=90), today - _dt.timedelta(days=5)), key="wr")
    if pw and len(rng) == 2:
        try:
            w = fetch_archive(pw[1], pw[2], str(rng[0]), str(rng[1]))
            w["time"] = pd.to_datetime(w["time"])
            fig = go.Figure()
            fig.add_scatter(x=w["time"], y=w["temperature_2m_max"], name="Max °C", line=dict(color="#ff6b6b", shape="spline"))
            fig.add_scatter(x=w["time"], y=w["temperature_2m_mean"], name="Mean °C", line=dict(color="#ffb347", width=3, shape="spline"))
            fig.add_scatter(x=w["time"], y=w["temperature_2m_min"], name="Min °C", line=dict(color="#4facfe", shape="spline"),
                            fill="tonexty", fillcolor="rgba(255,255,255,.06)")
            fig.add_bar(x=w["time"], y=w["precipitation_sum"], name="Rain (mm)", yaxis="y2", marker_color="rgba(79,172,254,.5)")
            fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="mm"), yaxis_title="°C",
                              xaxis=dict(rangeslider=dict(visible=True), tickformat="%a %d %b %Y"))
            st.plotly_chart(style(fig, f"Daily weather, {pw[0]}", 500), width="stretch")
        except Exception as ex:
            st.error(f"Could not fetch history: {ex}")


# ---------- INDIA MAP ----------
INDIA_CITIES = {
 "Delhi":(28.61,77.21),"Mumbai":(19.08,72.88),"Bengaluru":(12.97,77.59),"Chennai":(13.08,80.27),"Kolkata":(22.57,88.36),
 "Hyderabad":(17.39,78.49),"Ahmedabad":(23.02,72.57),"Pune":(18.52,73.86),"Jaipur":(26.91,75.79),"Lucknow":(26.85,80.95),
 "Kanpur":(26.45,80.33),"Nagpur":(21.15,79.09),"Indore":(22.72,75.86),"Bhopal":(23.26,77.41),"Patna":(25.59,85.14),
 "Ranchi":(23.34,85.31),"Bhubaneswar":(20.30,85.82),"Visakhapatnam":(17.69,83.22),"Vijayawada":(16.51,80.65),
 "Kochi":(9.93,76.27),"Thiruvananthapuram":(8.52,76.94),"Coimbatore":(11.02,76.96),"Madurai":(9.92,78.12),
 "Mysuru":(12.30,76.64),"Mangaluru":(12.91,74.86),"Panaji":(15.50,73.83),"Surat":(21.17,72.83),"Vadodara":(22.31,73.18),
 "Rajkot":(22.30,70.80),"Chandigarh":(30.73,76.78),"Amritsar":(31.63,74.87),"Ludhiana":(30.90,75.86),"Dehradun":(30.32,78.03),
 "Shimla":(31.10,77.17),"Srinagar":(34.08,74.80),"Leh":(34.16,77.58),"Jammu":(32.73,74.86),"Varanasi":(25.32,83.01),
 "Agra":(27.18,78.02),"Raipur":(21.25,81.63),"Guwahati":(26.14,91.74),"Shillong":(25.58,91.89),"Imphal":(24.82,93.94),
 "Aizawl":(23.73,92.72),"Kohima":(25.67,94.11),"Agartala":(23.83,91.28),"Gangtok":(27.33,88.61),"Itanagar":(27.08,93.61),
 "Port Blair":(11.62,92.73),"Puducherry":(11.93,79.83),"Jodhpur":(26.24,73.02),"Udaipur":(24.59,73.71),"Nashik":(20.00,73.79),
 "Warangal":(17.97,79.59),"Tiruchirappalli":(10.79,78.70),"Jamshedpur":(22.80,86.18),"Siliguri":(26.73,88.40),"Kozhikode":(11.26,75.78)}

@st.cache_data(ttl=600)
def fetch_map_temps():
    names = list(INDIA_CITIES)
    lats = ",".join(str(INDIA_CITIES[n][0]) for n in names); lons = ",".join(str(INDIA_CITIES[n][1]) for n in names)
    r = requests.get("https://api.open-meteo.com/v1/forecast", params={
        "latitude": lats, "longitude": lons, "current": "temperature_2m,weather_code", "timezone": "auto"}, timeout=30)
    r.raise_for_status()
    js = r.json()
    if isinstance(js, dict): js = [js]
    return pd.DataFrame([{"city": n, "lat": INDIA_CITIES[n][0], "lon": INDIA_CITIES[n][1],
                          "temp": j["current"]["temperature_2m"], "code": j["current"]["weather_code"]}
                         for n, j in zip(names, js)])

with tab_map:
    st.markdown('<span class="badge live">● LIVE DATA</span> Click a city dot on the map of India to see its weather. Colours show the current temperature.', unsafe_allow_html=True)
    try:
        mdf = fetch_map_temps()
        mk = dict(size=17, color=mdf["temp"], colorscale="RdYlBu_r", cmin=0, cmax=40, showscale=True,
                  colorbar=dict(title="°C"))
        txt = [f"{t:.0f}°" for t in mdf["temp"]]
        kw = dict(lat=mdf["lat"], lon=mdf["lon"], mode="markers+text", marker=mk, text=txt, textposition="top center",
                  customdata=mdf["city"], hovertext=mdf["city"] + ", " + mdf["temp"].round(0).astype(int).astype(str) + " °C",
                  hoverinfo="text")
        mfig = go.Figure(go.Scattermap(**kw)) if hasattr(go, "Scattermap") else go.Figure(go.Scattermapbox(**kw))
        lay = dict(center=dict(lat=22.5, lon=80), zoom=3.4, style="open-street-map")
        if hasattr(go, "Scattermap"): mfig.update_layout(map=lay)
        else: mfig.update_layout(mapbox=lay)
        mfig.update_layout(height=620, margin=dict(l=0, r=0, t=0, b=0), uirevision="india")
        ev = st.plotly_chart(mfig, on_select="rerun", selection_mode="points", key="indiamap", width="stretch")
        picked = None
        try:
            pts = ev.selection.points if ev and ev.selection else []
            if pts: picked = pts[0].get("customdata")
            if isinstance(picked, list): picked = picked[0]
        except Exception:
            picked = None
        names = list(INDIA_CITIES)
        sel = st.selectbox("Or choose a city from the list", names,
                           index=names.index(picked) if picked in names else names.index("Bengaluru"), key="mapcity")
        if picked in names: sel = picked
        lat, lon = INDIA_CITIES[sel]
        d = fetch_live_full(lat, lon); c = d["current"]; desc, icon = wmo(c["weather_code"])
        st.markdown(f'''<div class="hero"><div><div class="city">📍 {sel}</div>
            <div class="temp">{c["temperature_2m"]:.0f}°C</div>
            <div class="desc">{desc} · feels like {c["apparent_temperature"]:.0f}°C</div>
            <div class="desc">Updated {c["time"].replace("T"," ")} local time</div></div><div class="icon">{icon}</div></div>''', unsafe_allow_html=True)
        st.write("")
        a, b, e, f = st.columns(4)
        card(a, "Humidity", f'{c["relative_humidity_2m"]}%'); card(b, "Rain now", f'{c["precipitation"]} mm')
        card(e, "Wind", f'{c["wind_speed_10m"]} km/h'); card(f, "Feels like", f'{c["apparent_temperature"]:.0f}°C')
        h = pd.DataFrame(d["hourly"]); h["time"] = pd.to_datetime(h["time"])
        g = go.Figure()
        g.add_bar(x=h["time"], y=h["precipitation"], name="Rain (mm)", yaxis="y2", marker_color="rgba(79,172,254,.6)", hovertemplate="%{y} mm")
        g.add_scatter(x=h["time"], y=h["temperature_2m"], name="Temperature (°C)", mode="lines+markers",
                      line=dict(color="#ffb347", width=3, shape="spline"), hovertemplate="%{y} °C")
        g.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="Rain mm"), yaxis=dict(title="°C"),
                        xaxis=dict(tickformat="%d %b\n%I:%M %p"))
        style(g, f"Hourly forecast, {sel} (hover for date and time)", 400)
        st.plotly_chart(g, width="stretch", key="mapchart")
    except Exception as ex:
        st.error(f"Could not load the map (check internet): {ex}")
