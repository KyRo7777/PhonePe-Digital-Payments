"""Interactive PhonePe geo-dashboard. Run: streamlit run app.py

Sidebar: year, quarter, metric (value / count / users / merchants) and state.
Main: KPI tiles, choropleth, top-10 table, trend chart. All numbers come from phonepe.py and data/*.csv.
"""
import pandas as pd
import plotly.express as px
import streamlit as st

import phonepe as P

st.set_page_config(page_title="PhonePe Pulse dashboard", layout="wide")


@st.cache_data
def load():
    t = P.load_all()
    gj = P.geojson()
    mt = t["map_transaction"]
    return t, gj, mt


t, gj, mt = load()
METRICS = {"Transaction value (Rs lakh crore)": "value", "Transaction count (million)": "count",
           "Registered users (million)": "users", "Registered merchants (million)": "merchants"}

st.title("India's digital payments on PhonePe, 2018 - 2026 H1")
st.caption("Source: PhonePe Pulse (CDLA-Permissive-2.0). Value = sum of district transaction amounts. Users and merchants are quarter-end registered counts.")

years = sorted(mt["year"].unique())
year = st.sidebar.selectbox("Year", years, index=len(years) - 2)
quarters = sorted(mt.loc[mt["year"] == year, "quarter"].unique())
quarter = st.sidebar.selectbox("Quarter", quarters, index=len(quarters) - 1)
metric_label = st.sidebar.selectbox("Metric", list(METRICS))
metric = METRICS[metric_label]
states = ["All India"] + sorted(mt["state"].unique())
state = st.sidebar.selectbox("State", states)


def state_table(y, q):
    m = mt[(mt["year"] == y) & (mt["quarter"] == q)].groupby("state")[["count", "amount"]].sum()
    u = t["aggregated_user"].query("year == @y and quarter == @q").set_index("state")["registered_count"]
    mer = t["aggregated_merchant"].query("year == @y and quarter == @q").set_index("state")["registered_count"]
    d = pd.DataFrame({"value": m["amount"] / P.LAKH_CRORE, "count": m["count"] / 1e6, "users": u / 1e6, "merchants": mer / 1e6})
    d["atv"] = m["amount"] / m["count"]
    d = d.reset_index()
    d["geo"] = d["state"].map(P.geo_name)
    return d


d = state_table(year, quarter)
view = d if state == "All India" else d[d["state"] == state]
k = st.columns(5)
k[0].metric("Value (Rs lakh crore)", f"{view['value'].sum():,.2f}")
k[1].metric("Transactions", f"{view['count'].sum():,.0f} M")
k[2].metric("Average ticket", f"Rs {(view['value'].sum() * P.LAKH_CRORE / (view['count'].sum() * 1e6)):,.0f}")
k[3].metric("Registered users", f"{view['users'].sum():,.1f} M")
k[4].metric("Registered merchants", f"{view['merchants'].sum():,.2f} M")

left, right = st.columns([3, 2])
with left:
    fig = px.choropleth(d, geojson=gj, locations="geo", featureidkey="properties.ST_NM", color=metric, color_continuous_scale="YlGnBu",
                        hover_name="state", labels={metric: metric_label}, title=f"{metric_label}, {year} Q{quarter}")
    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0), height=560, paper_bgcolor="rgba(0,0,0,0)",
                      coloraxis_colorbar=dict(orientation="h", y=-0.02, thickness=12, len=0.7, title=None))
    st.plotly_chart(fig, use_container_width=True)
with right:
    if state == "All India":
        st.subheader("Top 10 states")
        top = d.sort_values(metric, ascending=False).head(10)[["state", metric]]
    else:
        st.subheader(f"Top 10 districts in {state}")
        dd = mt[(mt["year"] == year) & (mt["quarter"] == quarter) & (mt["state"] == state)].copy()
        dd["value"], dd["count"] = dd["amount"] / P.LAKH_CRORE, dd["count"] / 1e6
        col = metric if metric in ("value", "count") else "value"
        top = dd.sort_values(col, ascending=False).head(10)[["district", col]]
    st.dataframe(top.reset_index(drop=True), hide_index=True, use_container_width=True)
    q = P.national_quarterly(t) if state == "All India" else None
    if state == "All India":
        series = q.assign(period=q["period"].astype(str)).set_index("period")["value_lc"]
    else:
        s = mt[mt["state"] == state].groupby("period")["amount"].sum() / P.LAKH_CRORE
        series = s.rename("value_lc")
        series.index = series.index.astype(str)
    tr = px.line(series.reset_index(), x="period", y="value_lc", title="Quarterly value (Rs lakh crore)", log_y=(state == "All India"))
    tr.add_vline(x=f"{year}Q{quarter}", line_dash="dash", line_color="#d1495b")
    tr.update_layout(margin=dict(l=0, r=0, t=40, b=0), height=300, xaxis_title=None, yaxis_title=None)
    tr.update_xaxes(nticks=9)
    st.plotly_chart(tr, use_container_width=True)
