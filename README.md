# PhonePe digital payments in India, 2018 - 2026 H1

Python and SQL analysis of the official PhonePe Pulse aggregates: how fast UPI payments grew, what they are used for, where the money moves
and where merchants lag users. 36 states and union territories, 783 districts, 34 quarters.

[![Dashboard overview: KPIs, map, trend, mix](images/01_dashboard_overview.png)](images/01_dashboard_overview.png)

## Key findings

1. **Explosive but slowing growth.** Yearly value rose from Rs 1.6 lakh crore (2018) to Rs 155.4 lakh crore (2025), a 92% CAGR;
   count rose from 1.1 bn to 128.5 bn (97% CAGR). The CAGR hides the slowdown: year-on-year growth in value fell from 286% (2019) to 20% (2025).
   H1 2026 alone is Rs 88.9 lakh crore.
2. **Smaller tickets.** The average transaction peaked at Rs 1,827 in 2020 and was Rs 1,209 in 2025.
3. **Merchant payments lead, and the lead widened.** Retail went from 49% to 62% of transactions, P2P from 47% to 32%.
   Retail was already ahead of P2P in 2018 (the guide says it "took over"). Utility bills peaked at 15% in 2021 and are 5.5% now.
4. **Concentrated geography.** Maharashtra 11.7%, Karnataka 11.6%, Telangana 10.9%, Andhra Pradesh 9.8%, Uttar Pradesh 8.7% = 53% of 2025 value.
   The top 10 of 783 districts carry 18%; Bengaluru Urban (Rs 7.9 lakh crore) is 2.2x the runner-up (Pune, Rs 3.6).
5. **The North-East grows fastest.** 2025 growth in the 8 North-Eastern states had a median of 29.2% (24% to 43%) against 18.7% elsewhere (India: 19.8%); Mann-Whitney p = 1.2e-05.
   Fastest: Meghalaya +43%, Manipur +40%, Lakshadweep +34%, Assam +31%. Slowest: Ladakh +14%, Puducherry +14%, Rajasthan +13%.
6. **Merchants lag users.** 712 M registered users and 50.7 M merchants in Q2 2026, 14.0 users per merchant.
   Highest: Ladakh 94, Lakshadweep 49, Sikkim 43, Andaman & Nicobar Islands 38; lowest: Uttar Pradesh 12, Delhi 11.
7. **COVID-19.** Value stalled in 2020 Q2 (-1.9%) and then jumped +47.5% in Q3; against the pre-COVID trend, Q2 2020 was -26% and Q3 -15%.
8. **No festive seasonality once growth is removed.** Q4 holds 28.6% of a year's value and Q1 21.6% (ANOVA p = 9.3e-06), but that is the market growing within each year:
   against a centred moving average the quarters are indistinguishable (p = 0.34; Q4 index 0.990). The guide hints at this ("de-trend for a stricter test"); the stricter test says there is no seasonal effect to plan for.

**Recommendations that hold up:** target merchant onboarding where users per merchant is highest (Ladakh, Sikkim, the island territories and the North-East); keep investing in the big southern and western metros, where value is concentrated;
back small-ticket merchant products given the falling ATV and rising Retail share. Not supported: "plan for Q4 peaks" (see finding 8).

## Gallery

| | |
|---|---|
| [![Growth](images/02_growth_value_count.png)](images/02_growth_value_count.png) | [![Payment mix](images/03_payment_mix.png)](images/03_payment_mix.png) |
| [![Choropleth of 2025 value](images/04_choropleth_value_2025.png)](images/04_choropleth_value_2025.png) | [![Users per merchant map](images/12_choropleth_users_per_merchant.png)](images/12_choropleth_users_per_merchant.png) |
| [![Top states and districts](images/05_top_states_districts.png)](images/05_top_states_districts.png) | [![District treemap](images/06_district_treemap_2025.png)](images/06_district_treemap_2025.png) |
| [![Growth by state](images/07_yoy_growth_by_state.png)](images/07_yoy_growth_by_state.png) | [![Average ticket size](images/08_atv_trend_and_states.png)](images/08_atv_trend_and_states.png) |
| [![Users vs merchants](images/09_users_vs_merchants.png)](images/09_users_vs_merchants.png) | [![COVID vs trend](images/10_covid_vs_trend.png)](images/10_covid_vs_trend.png) |
| [![Seasonality](images/11_seasonality.png)](images/11_seasonality.png) | [![Guide claims checked](images/13_guide_checks.png)](images/13_guide_checks.png) |

## Deliverables

| Deliverable (from the guide's checklist) | File |
|---|---|
| Analysis notebook, executed, with outputs | [phonepe_analysis.ipynb](phonepe_analysis.ipynb) |
| Interactive geo-dashboard (Streamlit): year, quarter, metric, state; KPI tiles, choropleth, top-10 table, trend | [app.py](app.py) |
| Interactive choropleth with a slider over all 34 quarters (plotly, open the downloaded file in a browser) | [dashboard/phonepe_value_by_quarter.html](dashboard/phonepe_value_by_quarter.html) |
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

* **The guide's 67 numeric claims, re-computed from the data:** 59 match, 3 are close (within one unit of the last printed digit), 5 differ. Each deviation is explained below.
* **Data validation (guide section 5A):** 14 of 14 tests pass: row counts of all 9 tables, district sums equal state totals for all 1,224 state-quarters, no negative values, no quarter gaps, no duplicates, 0 unmatched GeoJSON names.
* **DATA_PROFILE.md:** 121 of 121 items (rows, columns, duplicates, non-null and unique counts per column) match the CSVs.
* **Statistics (guide section 5B):** North-East test, quarterly ANOVA and ATV vs users-per-merchant Spearman reproduce; see the table.
* **Independent calculation:** 41 of 41 headline numbers recomputed with the standard library only (csv and dicts, own rank and Mann-Whitney code) agree with the pandas results.
* **Re-run on the final version:** a fresh clone of `main` (commit 91db145) was run end to end with `run_all.sh` on 2026-12-22: all 9 CSV checksums OK, 36 tests passed, independent check 41 of 41, guide checks 59 match / 3 close / 5 differ; the result files, images and README came out identical (only random ids and timestamps inside the notebook and the plotly html differ).
* **SQL = pandas:** the 7 SQL queries (window functions, joins) give the same numbers as pandas.
* **Data are byte-identical to the guide's copy:** the 9 CSVs rebuilt from the public PhonePe Pulse repo with the guide's own `flatten_pulse.py` match its files (SHA-256 in [data/SHA256SUMS](data/SHA256SUMS)).

### Where the guide is wrong or loose

| id | claim | guide | live | status | note |
|---|---|---|---|---|---|
| Y3 | Lakshadweep 2025 YoY (%) | 35 | 34.46 | close | 34.5% (the guide rounds up to 35). |
| Y9 | Three slowest states 2025 | Rajasthan, Tamil Nadu, Puducherry | Ladakh, Puducherry, Rajasthan | differs | Ladakh (+13.8%) is as slow as Puducherry (+13.8%): the three slowest are Rajasthan 13.0, Puducherry 13.8 and Ladakh 13.8. Tamil Nadu (+15.6%) is fourth slowest and the guide leaves Ladakh out. |
| U4 | Ladakh users per merchant | 88 | 93.77 | differs | Guide figure reproduces for Q4 2025 (U4b), not for Q2 2026, the quarter the guide names for the user and merchant totals. |
| U5 | Lakshadweep users per merchant | 47 | 49.25 | differs | Reproduces for Q4 2025 (U5b), not Q2 2026. |
| U6 | Meghalaya users per merchant | 45 | 37.72 | differs | Reproduces for Q4 2025 (U6b), not Q2 2026. In Q2 2026 Sikkim (42.5) and Andaman & Nicobar (38.1) are above Meghalaya (37.7). |
| U8 | Uttar Pradesh users per merchant | 11 | 11.51 | close | 11.5, so the guide's 11 is truncated, not rounded. |
| U9 | Three most merchant-starved states | Ladakh, Lakshadweep, Meghalaya | Ladakh, Lakshadweep, Sikkim | differs | In Q2 2026 the third is Sikkim, not Meghalaya; the guide's list is the Q4 2025 ranking (U9b). |
| C3 | Q3 2020 growth over Q2 2020 (%) | 48 | 47.46 | close | 47.5% (3.906 / 2.649); the guide's 48 matches the rounded figures 3.91 / 2.65. |

Other things found while checking:

* The guide's per-state users-per-merchant figures belong to **Q4 2025**, although the text ties them to Q2 2026 (see U4b-U9b in the full table: all match for Q4 2025).
* "Merchant payments took over" is not right: Retail already led P2P in 2018 (49.3% vs 47.3%).
* The seasonality claim is only true in the raw shares; it vanishes after de-trending (finding 8).
* The guide's code idea `pd.PeriodIndex(year=..., quarter=..., freq='Q')` no longer works in pandas 3 (`PeriodIndex.from_fields` replaces it).
* PhonePe Pulse has published 2026 Q3 since the guide was written; `scripts/build_data.sh` cuts the rebuilt data at 2026 Q2 so the files stay identical to the guide's.
* Claims that cannot be tested with this data: "southern states are over-represented relative to population" (no population data in the files).

<details><summary>All 67 claims, guide value vs live value</summary>

| id | section | claim | guide | live | status |
|---|---|---|---|---|---|
| G1 | Growth | Value 2018 (Rs lakh crore) | 1.6 | 1.63 | match |
| G2 | Growth | Value 2025 (Rs lakh crore) | 155.4 | 155.38 | match |
| G3 | Growth | Value CAGR 2018-2025 (%) | 92 | 91.80 | match |
| G4 | Growth | Count 2018 (bn) | 1.1 | 1.11 | match |
| G5 | Growth | Count 2025 (bn) | 128.5 | 128.54 | match |
| G6 | Growth | Count CAGR 2018-2025 (%) | 97 | 97.18 | match |
| G7 | Growth | Value H1 2026 (Rs lakh crore) | 88.9 | 88.94 | match |
| G8 | Growth | ATV peak year | 2020 | 2,020 | match |
| G9 | Growth | ATV in peak year (Rs) | 1827 | 1,827 | match |
| G10 | Growth | ATV 2025 (Rs) | 1209 | 1,209 | match |
| M1 | Mix | Retail share 2018 (%) | 49 | 49.27 | match |
| M2 | Mix | Retail share 2025 (%) | 62 | 61.94 | match |
| M3 | Mix | Retail share 2026 (%) | 63 | 63.22 | match |
| M4 | Mix | P2P share 2018 (%) | 47 | 47.27 | match |
| M5 | Mix | P2P share 2025 (%) | 32 | 32.01 | match |
| M6 | Mix | Utility peak year | 2021 | 2,021 | match |
| M7 | Mix | Utility share in peak year (%) | 15 | 14.86 | match |
| M8 | Mix | Utility share now, 2026 (%) | 6 | 5.53 | match |
| S0 | Geography | Top-5 states 2025 by value | Maharashtra, Karnataka, Telangana, Andhra Pradesh, Uttar Pradesh | Maharashtra, Karnataka, Telangana, Andhra Pradesh, Uttar Pradesh | match |
| S1 | Geography | Maharashtra share of 2025 value (%) | 11.7 | 11.75 | match |
| S2 | Geography | Karnataka share of 2025 value (%) | 11.6 | 11.55 | match |
| S3 | Geography | Telangana share of 2025 value (%) | 10.9 | 10.89 | match |
| S4 | Geography | Andhra Pradesh share of 2025 value (%) | 9.8 | 9.82 | match |
| S5 | Geography | Uttar Pradesh share of 2025 value (%) | 8.7 | 8.73 | match |
| D1 | Geography | Bengaluru Urban 2025 value (Rs lakh crore) | 7.9 | 7.92 | match |
| D2 | Geography | Pune 2025 value (Rs lakh crore) | 3.6 | 3.62 | match |
| D3 | Geography | Bengaluru Urban more than double the next district | True | True | match |
| D4 | Geography | Top-10 district share of 2025 value (%) | 18 | 18.11 | match |
| D5 | Geography | Number of districts in 2025 | 783 | 783.00 | match |
| Y1 | Growth by state | Meghalaya 2025 YoY (%) | 43 | 42.80 | match |
| Y2 | Growth by state | Manipur 2025 YoY (%) | 40 | 39.56 | match |
| Y3 | Growth by state | Lakshadweep 2025 YoY (%) | 35 | 34.46 | close |
| Y4 | Growth by state | Assam 2025 YoY (%) | 31 | 30.68 | match |
| Y5 | Growth by state | Rajasthan 2025 YoY (%) | 13 | 12.97 | match |
| Y6 | Growth by state | Tamil Nadu 2025 YoY (%) | 16 | 15.64 | match |
| Y7 | Growth by state | Puducherry 2025 YoY (%) | 14 | 13.83 | match |
| Y8 | Growth by state | Four fastest states 2025 | Meghalaya, Manipur, Lakshadweep, Assam | Meghalaya, Manipur, Lakshadweep, Assam | match |
| Y9 | Growth by state | Three slowest states 2025 | Rajasthan, Tamil Nadu, Puducherry | Ladakh, Puducherry, Rajasthan | differs |
| N1 | Growth by state | North-East states in the test | 8 | 8.00 | match |
| N2 | Growth by state | North-East lowest YoY (%) | 24 | 24.33 | match |
| N3 | Growth by state | North-East highest YoY (%) | 43 | 42.80 | match |
| N4 | Growth by state | Median YoY of the other states (%) | 18.7 | 18.74 | match |
| N5 | Growth by state | Mann-Whitney p, North-East vs rest | 1e-05 | 1.2425504802655886e-05 | match |
| U1 | Users vs merchants | Registered users Q2 2026 (M) | 712 | 711.65 | match |
| U2 | Users vs merchants | Registered merchants Q2 2026 (M) | 51 | 50.71 | match |
| U3 | Users vs merchants | National users per merchant | 14 | 14.04 | match |
| U4 | Users vs merchants | Ladakh users per merchant | 88 | 93.77 | differs |
| U5 | Users vs merchants | Lakshadweep users per merchant | 47 | 49.25 | differs |
| U6 | Users vs merchants | Meghalaya users per merchant | 45 | 37.72 | differs |
| U7 | Users vs merchants | Delhi users per merchant | 11 | 11.22 | match |
| U8 | Users vs merchants | Uttar Pradesh users per merchant | 11 | 11.51 | close |
| U9 | Users vs merchants | Three most merchant-starved states | Ladakh, Lakshadweep, Meghalaya | Ladakh, Lakshadweep, Sikkim | differs |
| U4b | Users vs merchants | Ladakh users per merchant (Q4 2025) | 88 | 88.28 | match |
| U5b | Users vs merchants | Lakshadweep users per merchant (Q4 2025) | 47 | 46.75 | match |
| U6b | Users vs merchants | Meghalaya users per merchant (Q4 2025) | 45 | 44.80 | match |
| U7b | Users vs merchants | Delhi users per merchant (Q4 2025) | 11 | 11.02 | match |
| U8b | Users vs merchants | Uttar Pradesh users per merchant (Q4 2025) | 11 | 11.31 | match |
| U9b | Users vs merchants | Three most merchant-starved states (Q4 2025) | Ladakh, Lakshadweep, Meghalaya | Ladakh, Lakshadweep, Meghalaya | match |
| C1 | COVID | Value Q1 2020 (Rs lakh crore) | 2.7 | 2.70 | match |
| C2 | COVID | Value Q2 2020 (Rs lakh crore) | 2.65 | 2.65 | match |
| C3 | COVID | Q3 2020 growth over Q2 2020 (%) | 48 | 47.46 | close |
| Q1 | Seasonality | Q4 share of annual value, 2021-2025 average (%) | 28.6 | 28.57 | match |
| Q2 | Seasonality | Q1 share of annual value, 2021-2025 average (%) | 21.6 | 21.59 | match |
| Q3 | Seasonality | ANOVA p, quarter share | 1e-05 | 9.276261574196965e-06 | match |
| R1 | ATV vs merchants | Spearman rho (ATV 2025 vs users per merchant) | 0.26 | 0.26 | match |
| R2 | ATV vs merchants | Spearman p | 0.13 | 0.13 | match |
| X1 | Data | States whose merchant series starts in 2019 | 3 | 3.00 | match |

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

* Transactions, users and merchants: [PhonePe Pulse](https://github.com/PhonePe/pulse), published by PhonePe under CDLA-Permissive-2.0, flattened with the guide's `scripts/flatten_pulse.py`.
* State boundaries for the maps: a public India states GeoJSON with 36 features (Ladakh and the merged Dadra and Nagar Haveli and Daman and Diu included), in `data/geo/`. Boundaries are for illustration only.
* Code and text: MIT licence (see [LICENSE](LICENSE)).

## Limits

* Value is the sum of district transaction amounts (the only table with rupee amounts); the aggregated and top tables have counts only.
* Users and merchants are registered counts at quarter end; users per merchant is a ratio of registrations, not of active users.
* The COVID comparison extrapolates a five-quarter pre-COVID trend, so the "vs trend" gaps are indicative.
* The Streamlit app is tested headless with Streamlit's own test runner (every metric, one state, the KPI value checked against the data) and was also opened once in a real browser (through a Codespaces forwarded port) to look at the layout. There is no committed screenshot of it: the pictures above are matplotlib renderings of the same views.
* The plotly slider file was built and its 34 frames checked, but not opened in a browser.
