"""Standalone interactive choropleth (plotly) with a slider over all 34 quarters: dashboard/phonepe_value_by_quarter.html"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import plotly.graph_objects as go

import phonepe as P

t = P.load_all()
gj = P.geojson()
m = t["map_transaction"].groupby(["state", "period"], as_index=False)["amount"].sum()
m["geo"] = m["state"].map(P.geo_name)
m["lc"] = m["amount"] / P.LAKH_CRORE
periods = sorted(m["period"].unique())
names = sorted(m["geo"].unique())


def z_for(p):
    d = m[m["period"] == p].set_index("geo")["lc"]
    return [float(d[s]) if s in d.index else None for s in names]


zmax = float(m["lc"].quantile(0.99))
fig = go.Figure(
    data=[go.Choropleth(geojson=gj, featureidkey="properties.ST_NM", locations=names, z=z_for(periods[-1]), zmin=0, zmax=zmax,
                        colorscale="YlGnBu", marker_line_width=0.4, marker_line_color="white",
                        colorbar=dict(title="Rs lakh crore<br>per quarter"), hovertemplate="%{location}<br>Rs %{z:.3f} lakh crore<extra></extra>")],
    frames=[go.Frame(data=[go.Choropleth(z=z_for(p))], name=str(p)) for p in periods])
steps = [dict(method="animate", label=str(p), args=[[str(p)], dict(mode="immediate", frame=dict(duration=0, redraw=True), transition=dict(duration=0))])
         for p in periods]
fig.update_layout(
    title="PhonePe transaction value by state and quarter (Rs lakh crore); colours capped at the 99th percentile",
    sliders=[dict(active=len(periods) - 1, steps=steps, currentvalue=dict(prefix="Quarter: "), pad=dict(t=30))],
    updatemenus=[dict(type="buttons", showactive=False, x=0.02, y=0.02, buttons=[
        dict(label="Play", method="animate", args=[None, dict(frame=dict(duration=350, redraw=True), fromcurrent=True, transition=dict(duration=0))]),
        dict(label="Pause", method="animate", args=[[None], dict(mode="immediate", frame=dict(duration=0, redraw=False))])])],
    margin=dict(l=0, r=0, t=60, b=0), height=720)
fig.update_geos(fitbounds="locations", visible=False)
out = P.ROOT / "dashboard" / "phonepe_value_by_quarter.html"
out.parent.mkdir(exist_ok=True)
fig.write_html(out, include_plotlyjs="cdn", full_html=True)
print("wrote", out, f"{out.stat().st_size / 1e6:.2f} MB")
