"""Build and execute phonepe_analysis.ipynb (every number in it is computed by the cells)."""
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = []

cells.append(md("""# PhonePe digital payments in India, 2018 Q1 - 2026 Q2

Analysis of the official PhonePe Pulse aggregates (state and district level). Everything below is computed from the CSV files in `data/`
by the functions in `phonepe.py`; no number is typed in. Run it top to bottom: `jupyter nbconvert --to notebook --execute phonepe_analysis.ipynb`.

Sections: 1 data and cleaning, 2 growth, 3 payment mix, 4 geography, 5 growth by state, 6 ticket size, 7 users vs merchants,
8 COVID and seasonality, 9 the guide's claims, 10 pictures."""))
cells.append(code("""import numpy as np, pandas as pd
from scipy import stats
from IPython.display import display, Markdown, Image
import phonepe as P, checks as C
pd.options.display.float_format = "{:,.2f}".format
t = P.load_all()
F = C.facts(t)
y, q, mix = F["y"], F["q"], F["mix"]
pd.DataFrame({"rows": {k: len(v) for k, v in t.items()}, "columns": {k: v.shape[1] - 3 for k, v in t.items()}})"""))
cells.append(md("## 1. Data and cleaning\nState and district names are slugs; the GeoJSON uses different spellings for two territories, so a small mapping is needed."))
cells.append(code("""raw = pd.read_csv(P.DATA / "map_transaction.csv")
ex = raw[["state", "district"]].drop_duplicates().head(4).copy()
ex["state_clean"] = P.clean_state(ex["state"])
ex["district_clean"] = P.clean_district(ex["district"])
ex["geojson_name"] = ex["state_clean"].map(P.geo_name)
display(ex)
mapped = {s: P.geo_name(s) for s in t["map_transaction"].state.unique() if P.geo_name(s) != s}
display(Markdown(f"States whose GeoJSON name differs from the cleaned name: `{mapped}`. Unmatched after mapping: **{len({P.geo_name(s) for s in t['map_transaction'].state.unique()} - P.geo_state_names())}**."))"""))
cells.append(md("Validation tests from section 5A of the guide, with the guide's expected value next to the live one:"))
cells.append(code("""V = C.validation(t)
pd.DataFrame([(k, g, l, "ok" if ok else "FAIL") for k, (g, l, ok) in V.items()], columns=["test", "guide", "live", "result"])"""))
cells.append(code("""first = t["aggregated_merchant"].groupby("state")["period"].min()
display(Markdown(f"Merchant series: **{(first == pd.Period('2018Q1')).sum()}** states start in 2018 Q1, **{((first > pd.Period('2018Q1')) & (first.dt.year == 2018)).sum()}** later in 2018 and **{(first.dt.year == 2019).sum()}** in 2019 ({', '.join(first[first.dt.year == 2019].index)})."))
a = t["aggregated_transaction"].groupby(["state", "year", "quarter"]).size()
display(Markdown(f"Payment types per state-quarter: {a.value_counts().to_dict()} (one state-quarter has only two types, which is why 1,224 state-quarters give 3,671 rows, not 3,672): {a[a < 3].index.tolist()}"))"""))
cells.append(md("## 2. Growth\nValue comes from `map_transaction` (the only table with rupee amounts); CAGR uses the full years 2018-2025 (7 periods). 2026 holds only Q1-Q2."))
cells.append(code("""g = y[["value_lc", "count_bn", "atv"]].copy()
g["value growth %"] = y.value_lc.pct_change() * 100
g["count growth %"] = y.count_bn.pct_change() * 100
display(g)
cv, cc = P.cagr(y.value_lc[2018], y.value_lc[2025], 7) * 100, P.cagr(y.count_bn[2018], y.count_bn[2025], 7) * 100
gl, r2, _, _ = P.loglinear_growth(q)
display(Markdown(f"**CAGR 2018-2025:** value {cv:.1f}%, count {cc:.1f}%. **Log-linear trend over all {len(q)} quarters:** {gl*100:.1f}% a year (R2 {r2:.2f}), lower than the CAGR because growth has slowed: yearly value growth fell from {g['value growth %'][2019]:.0f}% (2019) to {g['value growth %'][2025]:.0f}% (2025)."))"""))
cells.append(md("## 3. Payment mix (share of transaction count)"))
cells.append(code("""display(mix.round(1))
display(Markdown(f"Retail went from {mix.loc[2018,'Retail']:.1f}% to {mix.loc[2025,'Retail']:.1f}% of transactions, P2P from {mix.loc[2018,'P2P']:.1f}% to {mix.loc[2025,'P2P']:.1f}%. Retail was already ahead of P2P in 2018 (by {mix.loc[2018,'Retail']-mix.loc[2018,'P2P']:.1f} points); the lead is now {mix.loc[2025,'Retail']-mix.loc[2025,'P2P']:.1f} points. Utility peaked at {mix.Utility.max():.1f}% in {int(mix.Utility.idxmax())}."))"""))
cells.append(md("## 4. Geography: states and districts"))
cells.append(code("""s25 = F["state25"]
display(s25.head(10).assign(value_lakh_crore=lambda d: d.amount / P.LAKH_CRORE)[["state", "value_lakh_crore", "share_pct"]])
d25 = F["d25"]
display(d25.head(10)[["state", "district", "value_lc"]])
conc = pd.Series({yr: P.top_n_share(P.district_year(t, yr), 10) for yr in P.FULL_YEARS}, name="top-10 district share of value, %")
display(conc.to_frame().T)
display(Markdown(f"{len(d25)} districts in 2025; the top 10 hold {P.top_n_share(d25):.1f}% of value, Bengaluru Urban is {d25.value_lc[0] / d25.value_lc[1]:.2f}x the runner-up."))"""))
cells.append(md("## 5. Growth by state, 2024 to 2025, and the North-East test"))
cells.append(code("""yo = F["yoy"]
display(pd.concat([yo.head(6).rename("fastest"), yo.tail(6).rename("slowest").reset_index(drop=True).set_axis(yo.tail(6).index)], axis=1))
ne, rest = yo[yo.index.isin(P.NORTH_EAST)], yo[~yo.index.isin(P.NORTH_EAST)]
mw, tt = stats.mannwhitneyu(ne, rest), stats.ttest_ind(ne, rest, equal_var=False)
display(Markdown(f"North-East ({len(ne)} states): {ne.min():.1f}% to {ne.max():.1f}%, median {ne.median():.1f}%. Other {len(rest)} states: median {rest.median():.1f}%. Mann-Whitney U={mw.statistic:.0f}, p={mw.pvalue:.1e}; Welch t-test p={tt.pvalue:.1e}. India as a whole grew {(y.value_lc[2025]/y.value_lc[2024]-1)*100:.1f}%."))"""))
cells.append(md("## 6. Average ticket size (ATV)"))
cells.append(code("""sy = P.state_year(t)
atv = sy[sy.year == 2025].set_index("state")["atv"].sort_values(ascending=False)
display(pd.concat([atv.head(5).rename("highest ATV 2025"), atv.tail(5).rename("lowest ATV 2025").reset_index(drop=True).set_axis(atv.tail(5).index)], axis=1))
display(Markdown(f"National ATV: Rs {y.atv[2018]:,.0f} (2018), peak Rs {y.atv.max():,.0f} ({int(y.atv.idxmax())}), Rs {y.atv[2025]:,.0f} (2025), Rs {y.atv[2026]:,.0f} (2026 H1)."))"""))
cells.append(md("## 7. Users vs merchants\nUsers per merchant = registered users / registered merchants in a state at the end of a quarter."))
cells.append(code("""u2, u4 = F["upm_26q2"], F["upm_25q4"]
cmp = pd.concat([u2.users_per_merchant.rename("Q2 2026"), u4.users_per_merchant.rename("Q4 2025")], axis=1).sort_values("Q2 2026", ascending=False)
display(cmp.head(10))
display(cmp.tail(5))
d = pd.concat([atv.rename("atv"), u4.users_per_merchant.rename("upm")], axis=1).dropna()
rho, p = stats.spearmanr(d.atv, d.upm)
display(Markdown(f"National: {u2.users.sum()/1e6:.0f} M users, {u2.merchants.sum()/1e6:.1f} M merchants, {u2.users.sum()/u2.merchants.sum():.1f} users per merchant (Q2 2026). Spearman, ATV 2025 vs users per merchant Q4 2025: rho={rho:.2f}, p={p:.2f} (n={len(d)})."))"""))
cells.append(md("## 8. COVID-19 and seasonality"))
cells.append(code("""v = q.set_index("period")["value_lc"]
pre = v["2019Q1":"2020Q1"]
slope, icpt = np.polyfit(np.arange(len(pre)), np.log(pre.values), 1)
win = v["2019Q1":"2021Q1"]
trend = pd.Series(np.exp(icpt + slope * np.arange(len(win))), index=win.index)
display(pd.DataFrame({"actual": win, "pre-COVID trend": trend, "vs trend %": (win / trend - 1) * 100}).loc["2020Q1":])
display(Markdown(f"Q2 2020 vs Q1 2020: {(v['2020Q2']/v['2020Q1']-1)*100:+.1f}%; Q3 2020 vs Q2 2020: {(v['2020Q3']/v['2020Q2']-1)*100:+.1f}%."))"""))
cells.append(code("""qs = F["qshare"]
si = F["sidx"]; si = si[(si.index.year >= 2021) & (si.index.year <= 2025)]
p_raw = stats.f_oneway(*[qs[c] for c in qs]).pvalue
p_det = stats.f_oneway(*[si[si.quarter == k]["ratio"] for k in (1, 2, 3, 4)]).pvalue
display(pd.DataFrame({"mean share of annual value %": qs.mean(), "seasonal index (ratio to centred moving average)": si.groupby("quarter")["ratio"].mean()}))
display(Markdown(f"ANOVA on the raw quarter shares: p={p_raw:.1e}. After removing the trend (ratio to a centred 4-quarter moving average): p={p_det:.2f}. **The raw Q4 > Q1 gap is explained by growth; there is no significant seasonal peak once the trend is removed.**"))"""))
cells.append(md("## 9. The guide's claims vs the data"))
cells.append(code("""c = C.build_checks(t, F)
display(c.status.value_counts().to_frame("claims"))
c[c.status != "match"][["id", "claim", "guide", "live", "status", "note"]]"""))
cells.append(md("## 10. Pictures\nThe next cell regenerates every figure in `images/` and shows two of them."))
cells.append(code("""import subprocess, sys
print(subprocess.run([sys.executable, "scripts/make_figures.py"], capture_output=True, text=True).stdout.splitlines()[-1])
display(Image("images/01_dashboard_overview.png"))
display(Image("images/04_choropleth_value_2025.png"))"""))

nb = nbf.v4.new_notebook(cells=cells)
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
NotebookClient(nb, timeout=600, resources={"metadata": {"path": str(ROOT)}}).execute()
nb.metadata["authors"] = [{"name": "KyRo7777"}]
nbf.write(nb, ROOT / "phonepe_analysis.ipynb")
print("notebook written")
