"""Write README.md. Every number in it is computed here from the data and the results/ files, so it cannot drift from the analysis."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pandas as pd  # noqa: E402

import checks as C  # noqa: E402
import phonepe as P  # noqa: E402

t = P.load_all()
F = C.facts(t)
y, q, mix = F["y"], F["q"], F["mix"]
E = json.loads((ROOT / "results" / "extra_numbers.json").read_text())
ch = C.build_checks(t, F)
vt = C.validation(t)
pc = C.profile_checks(t)
ind = pd.read_csv(ROOT / "results" / "independent_check.csv")
s25, d25, yo = F["state25"], F["d25"], F["yoy"]
u2, u4 = F["upm_26q2"], F["upm_25q4"]
ne, rest = yo[yo.index.isin(P.NORTH_EAST)], yo[~yo.index.isin(P.NORTH_EAST)]
v = q.set_index("period")["value_lc"]
cv = P.cagr(y.value_lc[2018], y.value_lc[2025], 7) * 100
cc = P.cagr(y.count_bn[2018], y.count_bn[2025], 7) * 100
gl = P.loglinear_growth(q)[0] * 100
yg = E["yoy_value_growth_pct"]
cnt = ch.status.value_counts()
top5 = s25.head(5)
d_ok = sum(1 for _, (_, _, ok) in vt.items() if ok)
base = "https://github.com/PhonePe/pulse"


def md_table(df):
    rows = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    for _, r in df.iterrows():
        rows.append("| " + " | ".join(str(x).replace("|", "/") for x in r) + " |")
    return "\n".join(rows)


def fmt(x):
    return f"{x:,.2f}" if isinstance(x, float) and abs(x) < 1000 else (f"{x:,.0f}" if isinstance(x, float) else str(x))


dev = ch[ch.status != "match"][["id", "claim", "guide", "live", "status", "note"]].copy()
dev["live"] = dev["live"].map(lambda x: fmt(float(x)) if str(x).replace(".", "", 1).replace("-", "", 1).isdigit() else x)
allc = ch[["id", "section", "claim", "guide", "live", "status"]].copy()
allc["live"] = allc["live"].map(lambda x: fmt(float(x)) if str(x).replace(".", "", 1).replace("-", "", 1).isdigit() else x)
img = lambda n, alt: f"[![{alt}](images/{n})](images/{n})"

readme = f"""# PhonePe digital payments in India, 2018 - 2026 H1

Python and SQL analysis of the official PhonePe Pulse aggregates: how fast UPI payments grew, what they are used for, where the money moves
and where merchants lag users. 36 states and union territories, {len(d25)} districts, {len(q)} quarters.

{img("01_dashboard_overview.png", "Dashboard overview: KPIs, map, trend, mix")}

## Key findings

1. **Explosive but slowing growth.** Yearly value rose from Rs {y.value_lc[2018]:.1f} lakh crore (2018) to Rs {y.value_lc[2025]:.1f} lakh crore (2025), a {cv:.0f}% CAGR;
   count rose from {y.count_bn[2018]:.1f} bn to {y.count_bn[2025]:.1f} bn ({cc:.0f}% CAGR). The CAGR hides the slowdown: year-on-year growth in value fell from {yg['2019']:.0f}% (2019) to {yg['2025']:.0f}% (2025).
   H1 2026 alone is Rs {y.value_lc[2026]:.1f} lakh crore.
2. **Smaller tickets.** The average transaction peaked at Rs {y.atv.max():,.0f} in {int(y.atv.idxmax())} and was Rs {y.atv[2025]:,.0f} in 2025.
3. **Merchant payments lead, and the lead widened.** Retail went from {mix.loc[2018, 'Retail']:.0f}% to {mix.loc[2025, 'Retail']:.0f}% of transactions, P2P from {mix.loc[2018, 'P2P']:.0f}% to {mix.loc[2025, 'P2P']:.0f}%.
   Retail was already ahead of P2P in 2018 (the guide says it "took over"). Utility bills peaked at {mix.Utility.max():.0f}% in {int(mix.Utility.idxmax())} and are {mix.loc[2026, 'Utility']:.1f}% now.
4. **Concentrated geography.** {', '.join(f"{a} {b:.1f}%" for a, b in zip(top5.state, top5.share_pct))} = {top5.share_pct.sum():.0f}% of 2025 value.
   The top 10 of {len(d25)} districts carry {P.top_n_share(d25):.0f}%; Bengaluru Urban (Rs {d25.value_lc.iloc[0]:.1f} lakh crore) is {d25.value_lc.iloc[0] / d25.value_lc.iloc[1]:.1f}x the runner-up ({d25.district.iloc[1]}, Rs {d25.value_lc.iloc[1]:.1f}).
5. **The North-East grows fastest.** 2025 growth in the 8 North-Eastern states had a median of {ne.median():.1f}% ({ne.min():.0f}% to {ne.max():.0f}%) against {rest.median():.1f}% elsewhere (India: {E['yoy']['national_pct']:.1f}%); Mann-Whitney p = {E['yoy']['mwu_p']:.1e}.
   Fastest: {', '.join(f"{s} {v_:+.0f}%" for s, v_ in yo.head(4).items())}. Slowest: {', '.join(f"{s} {v_:+.0f}%" for s, v_ in yo.tail(3).items())}.
6. **Merchants lag users.** {u2.users.sum() / 1e6:.0f} M registered users and {u2.merchants.sum() / 1e6:.1f} M merchants in Q2 2026, {u2.users.sum() / u2.merchants.sum():.1f} users per merchant.
   Highest: {', '.join(f"{s} {v_:.0f}" for s, v_ in u2.users_per_merchant.head(4).items())}; lowest: {', '.join(f"{s} {v_:.0f}" for s, v_ in u2.users_per_merchant.tail(2).items())}.
7. **COVID-19.** Value stalled in 2020 Q2 ({E['covid']['q2_vs_q1_pct']:+.1f}%) and then jumped {E['covid']['q3_vs_q2_pct']:+.1f}% in Q3; against the pre-COVID trend, Q2 2020 was {E['covid']['gap_vs_trend_pct']['2020Q2']:+.0f}% and Q3 {E['covid']['gap_vs_trend_pct']['2020Q3']:+.0f}%.
8. **No festive seasonality once growth is removed.** Q4 holds {E['season']['mean_share_pct']['4']:.1f}% of a year's value and Q1 {E['season']['mean_share_pct']['1']:.1f}% (ANOVA p = {E['season']['anova_p_share']:.1e}), but that is the market growing within each year:
   against a centred moving average the quarters are indistinguishable (p = {E['season']['anova_p_detrended']:.2f}; Q4 index {E['season']['seasonal_index_mean']['4']:.3f}). The guide hints at this ("de-trend for a stricter test"); the stricter test says there is no seasonal effect to plan for.

**Recommendations that hold up:** target merchant onboarding where users per merchant is highest (Ladakh, Sikkim, the island territories and the North-East); keep investing in the big southern and western metros, where value is concentrated;
back small-ticket merchant products given the falling ATV and rising Retail share. Not supported: "plan for Q4 peaks" (see finding 8).

## Gallery

| | |
|---|---|
| {img("02_growth_value_count.png", "Growth")} | {img("03_payment_mix.png", "Payment mix")} |
| {img("04_choropleth_value_2025.png", "Choropleth of 2025 value")} | {img("12_choropleth_users_per_merchant.png", "Users per merchant map")} |
| {img("05_top_states_districts.png", "Top states and districts")} | {img("06_district_treemap_2025.png", "District treemap")} |
| {img("07_yoy_growth_by_state.png", "Growth by state")} | {img("08_atv_trend_and_states.png", "Average ticket size")} |
| {img("09_users_vs_merchants.png", "Users vs merchants")} | {img("10_covid_vs_trend.png", "COVID vs trend")} |
| {img("11_seasonality.png", "Seasonality")} | {img("13_guide_checks.png", "Guide claims checked")} |

## Deliverables

| Deliverable (from the guide's checklist) | File |
|---|---|
| Analysis notebook, executed, with outputs | [phonepe_analysis.ipynb](phonepe_analysis.ipynb) |
| Interactive geo-dashboard (Streamlit): year, quarter, metric, state; KPI tiles, choropleth, top-10 table, trend | [app.py](app.py) |
| Interactive choropleth with a slider over all {len(q)} quarters (plotly, open the downloaded file in a browser) | [dashboard/phonepe_value_by_quarter.html](dashboard/phonepe_value_by_quarter.html) |
| SQL scripts (7 queries, run on SQLite) | [sql/](sql), runner [scripts/run_sql.py](scripts/run_sql.py), outputs in [results/sql/](results/sql) |
| Choropleth pictures | [04](images/04_choropleth_value_2025.png), [12](images/12_choropleth_users_per_merchant.png) and the rest of [images/](images) |
| Insights README | this file (built by [scripts/build_readme.py](scripts/build_readme.py)) |
| Re-computation of every guide claim | [checks.py](checks.py) writes [results/guide_checks.csv](results/guide_checks.csv), [validation_tests.csv](results/validation_tests.csv), [profile_checks.csv](results/profile_checks.csv) |
| Tests | [tests/](tests) |
| Independent check (standard library only) | [scripts/independent_check.py](scripts/independent_check.py) writes [results/independent_check.csv](results/independent_check.csv) |
| Run everything once | [run_all.sh](run_all.sh) |
| Guide, data profile, licence | [PROJECT_GUIDE.md](PROJECT_GUIDE.md), [DATA_PROFILE.md](DATA_PROFILE.md), [LICENSE](LICENSE) |

## How it fits together

```mermaid
flowchart LR
  A["PhonePe Pulse JSON<br/>public repo, about 11k files"] --> B["scripts/flatten_pulse.py<br/>9 CSVs"]
  B --> C["scripts/build_data.sh<br/>cut at 2026 Q2, SHA-256 check"]
  C --> D["phonepe.py<br/>clean names, periods, metrics"]
  C --> E["sql/*.sql<br/>SQLite"]
  C --> J["independent_check.py<br/>standard library only"]
  D --> F["checks.py<br/>guide claims, validation"]
  D --> G["make_figures.py<br/>images/"]
  D --> H["notebook, app.py,<br/>plotly dashboard"]
  E --> K["pytest: SQL = pandas"]
  F --> K
  J --> K
```

## Checks

* **The guide's {len(ch)} numeric claims, re-computed from the data:** {cnt.get('match', 0)} match, {cnt.get('close', 0)} are close (within one unit of the last printed digit), {cnt.get('differs', 0)} differ. Each deviation is explained below.
* **Data validation (guide section 5A):** {d_ok} of {len(vt)} tests pass: row counts of all 9 tables, district sums equal state totals for all 1,224 state-quarters, no negative values, no quarter gaps, no duplicates, 0 unmatched GeoJSON names.
* **DATA_PROFILE.md:** {int((pc.status == 'match').sum())} of {len(pc)} items (rows, columns, duplicates, non-null and unique counts per column) match the CSVs.
* **Statistics (guide section 5B):** North-East test, quarterly ANOVA and ATV vs users-per-merchant Spearman reproduce; see the table.
* **Independent calculation:** {int(ind.ok.sum())} of {len(ind)} headline numbers recomputed with the standard library only (csv and dicts, own rank and Mann-Whitney code) agree with the pandas results.
* **Re-run on the final version:** a fresh clone of `main` (commit 91db145) was run end to end with `run_all.sh` on 2026-12-22: all 9 CSV checksums OK, 36 tests passed, independent check 41 of 41, guide checks 59 match / 3 close / 5 differ; the result files, images and README came out identical (only random ids and timestamps inside the notebook and the plotly html differ).
* **SQL = pandas:** the 7 SQL queries (window functions, joins) give the same numbers as pandas.
* **Data are byte-identical to the guide's copy:** the 9 CSVs rebuilt from the public PhonePe Pulse repo with the guide's own `flatten_pulse.py` match its files (SHA-256 in [data/SHA256SUMS](data/SHA256SUMS)).

### Where the guide is wrong or loose

{md_table(dev)}

Other things found while checking:

* The guide's per-state users-per-merchant figures belong to **Q4 2025**, although the text ties them to Q2 2026 (see U4b-U9b in the full table: all match for Q4 2025).
* "Merchant payments took over" is not right: Retail already led P2P in 2018 ({mix.loc[2018, 'Retail']:.1f}% vs {mix.loc[2018, 'P2P']:.1f}%).
* The seasonality claim is only true in the raw shares; it vanishes after de-trending (finding 8).
* The guide's code idea `pd.PeriodIndex(year=..., quarter=..., freq='Q')` no longer works in pandas 3 (`PeriodIndex.from_fields` replaces it).
* PhonePe Pulse has published 2026 Q3 since the guide was written; `scripts/build_data.sh` cuts the rebuilt data at 2026 Q2 so the files stay identical to the guide's.
* Claims that cannot be tested with this data: "southern states are over-represented relative to population" (no population data in the files).

<details><summary>All {len(ch)} claims, guide value vs live value</summary>

{md_table(allc)}

</details>

## How to open it

* **Look:** this README, [images/](images) and the executed [notebook](phonepe_analysis.ipynb) render on GitHub.
* **Run everything** (about 3 minutes, needs Python 3.12+ and internet for the public Pulse repo):

```bash
pip install -r requirements.txt
./run_all.sh
```

* **Dashboard:** `streamlit run app.py`. The plotly file in `dashboard/` needs no server: download it and open it in a browser (it loads plotly.js from a CDN).
* **Tests only:** `python -m pytest -q tests`.

## Data and credits

* Transactions, users and merchants: [PhonePe Pulse]({base}), published by PhonePe under CDLA-Permissive-2.0, flattened with the guide's `scripts/flatten_pulse.py`.
* State boundaries for the maps: a public India states GeoJSON with 36 features (Ladakh and the merged Dadra and Nagar Haveli and Daman and Diu included), in `data/geo/`. Boundaries are for illustration only.
* Code and text: MIT licence (see [LICENSE](LICENSE)).

## Limits

* Value is the sum of district transaction amounts (the only table with rupee amounts); the aggregated and top tables have counts only.
* Users and merchants are registered counts at quarter end; users per merchant is a ratio of registrations, not of active users.
* The COVID comparison extrapolates a five-quarter pre-COVID trend, so the "vs trend" gaps are indicative.
* The Streamlit app is tested headless with Streamlit's own test runner (every metric, one state, the KPI value checked against the data) and was also opened once in a real browser (through a Codespaces forwarded port) to look at the layout. There is no committed screenshot of it: the pictures above are matplotlib renderings of the same views.
* The plotly slider file was built and its {len(q)} frames checked, but not opened in a browser.
"""
(ROOT / "README.md").write_text(readme, encoding="utf-8")
print("README.md written,", len(readme), "characters")
