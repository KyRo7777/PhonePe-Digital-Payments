"""Loading, cleaning and metric helpers for the PhonePe Pulse analysis.

Every number in the README, the notebook and the figures comes from the functions in this module,
which read the CSVs in ``data/``. Nothing is typed in by hand.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
GEOJSON = DATA / "geo" / "india_states.geojson"

LAKH_CRORE = 1e12          # 1 lakh crore = 1e5 * 1e7 = 1e12 rupees
FULL_YEARS = list(range(2018, 2026))   # 2026 only has Q1-Q2
NORTH_EAST = ["Arunachal Pradesh", "Assam", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Sikkim", "Tripura"]

# display name -> name used in the GeoJSON (guide step 3: "a mapping to GeoJSON names")
GEO_NAME_MAP = {
    "Andaman & Nicobar Islands": "Andaman & Nicobar",
    "Dadra & Nagar Haveli & Daman & Diu": "Dadra and Nagar Haveli and Daman and Diu",
}


def clean_state(slug: pd.Series) -> pd.Series:
    """'andaman-&-nicobar-islands' -> 'Andaman & Nicobar Islands'."""
    return slug.str.replace("-", " ", regex=False).str.title()


def clean_district(name: pd.Series) -> pd.Series:
    """'bengaluru urban district' -> 'Bengaluru Urban'."""
    return name.str.replace(" district", "", regex=False).str.title()


def add_period(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["period"] = pd.PeriodIndex.from_fields(year=df["year"], quarter=df["quarter"], freq="Q")
    return df


def load(name: str) -> pd.DataFrame:
    """Read one CSV from data/ and add tidy state / district names and a quarterly period."""
    df = pd.read_csv(DATA / f"{name}.csv")
    df["state_slug"] = df["state"]
    df["state"] = clean_state(df["state"])
    for col in ("district", "entity"):
        if col in df:
            df[col] = clean_district(df[col])
    return add_period(df)


def load_all() -> dict:
    names = ["aggregated_transaction", "aggregated_user", "aggregated_merchant",
             "map_transaction", "map_user", "map_merchant",
             "top_transaction", "top_user", "top_merchant"]
    return {n: load(n) for n in names}


def geo_name(state: str) -> str:
    return GEO_NAME_MAP.get(state, state)


def geojson() -> dict:
    return json.loads(GEOJSON.read_text())


def geo_state_names() -> set:
    return {f["properties"]["ST_NM"] for f in geojson()["features"]}


# ---------------------------------------------------------------- growth
def national_quarterly(t: dict) -> pd.DataFrame:
    """National value (rupees) and count per quarter. Value comes from map_transaction (the only table with amounts)."""
    g = t["map_transaction"].groupby(["year", "quarter"], as_index=False)[["count", "amount"]].sum()
    g["period"] = pd.PeriodIndex.from_fields(year=g["year"], quarter=g["quarter"], freq="Q")
    g["atv"] = g["amount"] / g["count"]
    g["value_lc"] = g["amount"] / LAKH_CRORE
    return g


def national_yearly(t: dict) -> pd.DataFrame:
    q = national_quarterly(t)
    y = q.groupby("year", as_index=False)[["count", "amount"]].sum()
    y["atv"] = y["amount"] / y["count"]
    y["value_lc"] = y["amount"] / LAKH_CRORE
    y["count_bn"] = y["count"] / 1e9
    return y.set_index("year")


def cagr(first: float, last: float, years: int) -> float:
    return (last / first) ** (1 / years) - 1


def mix_by_year(t: dict) -> pd.DataFrame:
    """Share of transaction COUNT by payment type per year (percent)."""
    a = t["aggregated_transaction"].groupby(["year", "transaction_type"])["count"].sum().unstack()
    return a.div(a.sum(axis=1), axis=0) * 100


# ---------------------------------------------------------------- geography
def state_year(t: dict) -> pd.DataFrame:
    m = t["map_transaction"].groupby(["state", "year"], as_index=False)[["count", "amount"]].sum()
    m["atv"] = m["amount"] / m["count"]
    return m


def state_share(t: dict, year: int) -> pd.DataFrame:
    m = state_year(t)
    m = m[m["year"] == year].copy()
    m["share_pct"] = m["amount"] / m["amount"].sum() * 100
    return m.sort_values("amount", ascending=False).reset_index(drop=True)


def state_yoy(t: dict, y0: int, y1: int) -> pd.Series:
    m = state_year(t).pivot(index="state", columns="year", values="amount")
    return ((m[y1] / m[y0] - 1) * 100).sort_values(ascending=False)


def district_year(t: dict, year: int) -> pd.DataFrame:
    m = t["map_transaction"]
    m = m[m["year"] == year].groupby(["state", "district"], as_index=False)[["count", "amount"]].sum()
    m["value_lc"] = m["amount"] / LAKH_CRORE
    return m.sort_values("amount", ascending=False).reset_index(drop=True)


def top_n_share(df: pd.DataFrame, n: int = 10) -> float:
    return df["amount"].head(n).sum() / df["amount"].sum() * 100


# ---------------------------------------------------------------- users vs merchants
def users_per_merchant(t: dict, year: int, quarter: int) -> pd.DataFrame:
    u = t["aggregated_user"].query("year == @year and quarter == @quarter").set_index("state")["registered_count"]
    m = t["aggregated_merchant"].query("year == @year and quarter == @quarter").set_index("state")["registered_count"]
    d = pd.DataFrame({"users": u, "merchants": m}).dropna()
    d["users_per_merchant"] = d["users"] / d["merchants"]
    return d.sort_values("users_per_merchant", ascending=False)


# ---------------------------------------------------------------- seasonality and trend
def quarter_share_of_year(t: dict, years) -> pd.DataFrame:
    q = national_quarterly(t)
    q = q[q["year"].isin(years)]
    p = q.pivot(index="year", columns="quarter", values="amount")
    return p.div(p.sum(axis=1), axis=0) * 100


def seasonal_index(q: pd.DataFrame) -> pd.DataFrame:
    """Ratio of each quarter's value to its centred 4-quarter moving average (removes trend growth)."""
    s = q.set_index("period")["amount"].astype(float)
    ma = s.rolling(4).mean().rolling(2).mean().shift(-2)   # centred 2x4 moving average
    out = (s / ma).dropna().rename("ratio").to_frame()
    out["quarter"] = out.index.quarter
    return out


def loglinear_growth(q: pd.DataFrame, col: str = "amount"):
    """OLS of ln(value) on quarter index -> implied annual growth rate."""
    y = np.log(q[col].astype(float).to_numpy())
    x = np.arange(len(y))
    slope, intercept = np.polyfit(x, y, 1)
    resid = y - (intercept + slope * x)
    r2 = 1 - resid.var() / y.var()
    return float(np.exp(4 * slope) - 1), float(r2), float(slope), float(intercept)
