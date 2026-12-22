"""The guide's claims (PROJECT_GUIDE.md) re-computed from the data.

Every row of results/guide_checks.csv holds the number printed in the guide, the live number computed here
from data/*.csv, and a status:
  match   - the live number rounds to the guide's number
  close   - within one unit of the guide's last printed digit (rounding / definition noise)
  differs - the guide's claim is not reproduced; ``note`` says why

Run ``python checks.py`` to refresh results/guide_checks.csv and results/key_numbers.json.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import phonepe as P

RESULTS = P.ROOT / "results"

# Explanations for every claim that is not reproduced (filled in after looking at the live numbers).
NOTES = {
    "Y3": "34.5% (the guide rounds up to 35).",
    "Y9": "Ladakh (+13.8%) is as slow as Puducherry (+13.8%): the three slowest are Rajasthan 13.0, Puducherry 13.8 and Ladakh 13.8. Tamil Nadu (+15.6%) is fourth slowest and the guide leaves Ladakh out.",
    "U4": "Guide figure reproduces for Q4 2025 (U4b), not for Q2 2026, the quarter the guide names for the user and merchant totals.",
    "U5": "Reproduces for Q4 2025 (U5b), not Q2 2026.",
    "U6": "Reproduces for Q4 2025 (U6b), not Q2 2026. In Q2 2026 Sikkim (42.5) and Andaman & Nicobar (38.1) are above Meghalaya (37.7).",
    "U8": "11.5, so the guide's 11 is truncated, not rounded.",
    "U9": "In Q2 2026 the third is Sikkim, not Meghalaya; the guide's list is the Q4 2025 ranking (U9b).",
    "C3": "47.5% (3.906 / 2.649); the guide's 48 matches the rounded figures 3.91 / 2.65.",
}


def judge(guide, live, decimals):
    """Return 'match' / 'close' / 'differs' for numeric claims; decimals=None means exact equality."""
    if decimals is None:
        return "match" if guide == live else "differs"
    unit = 10 ** (-decimals)
    if abs(round(live, decimals) - guide) < unit / 2:
        return "match"
    if abs(live - guide) <= unit * 1.0001:
        return "close"
    return "differs"


def judge_p(guide, live):
    """p-values quoted as 'about 1e-5': match within a factor of 3, close within a factor of 10."""
    r = abs(np.log10(live / guide))
    return "match" if r <= 0.5 else ("close" if r <= 1 else "differs")


def quarter_gaps(df):
    """States with missing quarters between their first and last appearance."""
    out = {}
    for s, g in df.groupby("state"):
        p = pd.PeriodIndex(g["period"].drop_duplicates().sort_values())
        miss = pd.period_range(p.min(), p.max(), freq="Q").difference(p)
        if len(miss):
            out[s] = [str(m) for m in miss]
    return out


def facts(t):
    """All live numbers the checks and the README need, in one dictionary."""
    F = {}
    y = P.national_yearly(t)
    q = P.national_quarterly(t)
    F["y"], F["q"] = y, q
    mix = P.mix_by_year(t)
    F["mix"] = mix
    F["state25"] = P.state_share(t, 2025)
    F["d25"] = P.district_year(t, 2025)
    F["yoy"] = P.state_yoy(t, 2024, 2025)
    F["upm_26q2"] = P.users_per_merchant(t, 2026, 2)
    F["upm_25q4"] = P.users_per_merchant(t, 2025, 4)
    F["qshare"] = P.quarter_share_of_year(t, range(2021, 2026))
    F["sidx"] = P.seasonal_index(q)
    return F


def build_checks(t, F=None):
    F = F or facts(t)
    y, q, mix, s25, d25, yoy = F["y"], F["q"], F["mix"], F["state25"], F["d25"], F["yoy"]
    upm, upm25, qs = F["upm_26q2"], F["upm_25q4"], F["qshare"]
    rows = []

    def add(cid, section, claim, guide, live, dec=0, kind="num", note=None):
        if kind == "p":
            status = judge_p(guide, live)
        elif kind == "text":
            status = "match" if guide == live else "differs"
        else:
            status = judge(guide, live, dec)
        diff = (live - guide) if kind == "num" and isinstance(live, (int, float, np.floating)) else ""
        rows.append(dict(id=cid, section=section, claim=claim, guide=guide,
                         live=live if kind in ("text", "p") else round(float(live), 4) if not isinstance(live, (int, str)) else live,
                         diff=round(float(diff), 4) if diff != "" else "", status=status,
                         note=note or NOTES.get(cid, "")))

    # ---- growth
    add("G1", "Growth", "Value 2018 (Rs lakh crore)", 1.6, y.value_lc[2018], 1)
    add("G2", "Growth", "Value 2025 (Rs lakh crore)", 155.4, y.value_lc[2025], 1)
    add("G3", "Growth", "Value CAGR 2018-2025 (%)", 92, P.cagr(y.value_lc[2018], y.value_lc[2025], 7) * 100, 0)
    add("G4", "Growth", "Count 2018 (bn)", 1.1, y.count_bn[2018], 1)
    add("G5", "Growth", "Count 2025 (bn)", 128.5, y.count_bn[2025], 1)
    add("G6", "Growth", "Count CAGR 2018-2025 (%)", 97, P.cagr(y.count_bn[2018], y.count_bn[2025], 7) * 100, 0)
    add("G7", "Growth", "Value H1 2026 (Rs lakh crore)", 88.9, y.value_lc[2026], 1)
    add("G8", "Growth", "ATV peak year", 2020, int(y.atv.idxmax()), None)
    add("G9", "Growth", "ATV in peak year (Rs)", 1827, y.atv.max(), 0)
    add("G10", "Growth", "ATV 2025 (Rs)", 1209, y.atv[2025], 0)
    # ---- mix (share of transaction count)
    add("M1", "Mix", "Retail share 2018 (%)", 49, mix.loc[2018, "Retail"], 0)
    add("M2", "Mix", "Retail share 2025 (%)", 62, mix.loc[2025, "Retail"], 0)
    add("M3", "Mix", "Retail share 2026 (%)", 63, mix.loc[2026, "Retail"], 0)
    add("M4", "Mix", "P2P share 2018 (%)", 47, mix.loc[2018, "P2P"], 0)
    add("M5", "Mix", "P2P share 2025 (%)", 32, mix.loc[2025, "P2P"], 0)
    add("M6", "Mix", "Utility peak year", 2021, int(mix["Utility"].idxmax()), None)
    add("M7", "Mix", "Utility share in peak year (%)", 15, mix["Utility"].max(), 0)
    add("M8", "Mix", "Utility share now, 2026 (%)", 6, mix.loc[2026, "Utility"], 0)
    # ---- geography
    top5 = list(s25["state"].head(5))
    add("S0", "Geography", "Top-5 states 2025 by value", "Maharashtra, Karnataka, Telangana, Andhra Pradesh, Uttar Pradesh",
        ", ".join(top5), kind="text")
    for i, (name, g) in enumerate([("Maharashtra", 11.7), ("Karnataka", 11.6), ("Telangana", 10.9),
                                   ("Andhra Pradesh", 9.8), ("Uttar Pradesh", 8.7)], 1):
        add(f"S{i}", "Geography", f"{name} share of 2025 value (%)", g, float(s25.set_index("state").loc[name, "share_pct"]), 1)
    add("D1", "Geography", "Bengaluru Urban 2025 value (Rs lakh crore)", 7.9, float(d25.set_index("district").loc["Bengaluru Urban", "value_lc"]), 1)
    add("D2", "Geography", "Pune 2025 value (Rs lakh crore)", 3.6, float(d25.set_index("district").loc["Pune", "value_lc"]), 1)
    add("D3", "Geography", "Bengaluru Urban more than double the next district", True,
        bool(d25.value_lc.iloc[0] > 2 * d25.value_lc.iloc[1]), kind="text")
    add("D4", "Geography", "Top-10 district share of 2025 value (%)", 18, P.top_n_share(d25, 10), 0)
    add("D5", "Geography", "Number of districts in 2025", 783, len(d25), None)
    # ---- growth by state
    for cid, name, g in [("Y1", "Meghalaya", 43), ("Y2", "Manipur", 40), ("Y3", "Lakshadweep", 35), ("Y4", "Assam", 31),
                         ("Y5", "Rajasthan", 13), ("Y6", "Tamil Nadu", 16), ("Y7", "Puducherry", 14)]:
        add(cid, "Growth by state", f"{name} 2025 YoY (%)", g, float(yoy[name]), 0)
    add("Y8", "Growth by state", "Four fastest states 2025", "Meghalaya, Manipur, Lakshadweep, Assam",
        ", ".join(yoy.head(4).index), kind="text")
    add("Y9", "Growth by state", "Three slowest states 2025", "Rajasthan, Tamil Nadu, Puducherry",
        ", ".join(sorted(yoy.tail(3).index)), kind="text")
    ne, rest = yoy[yoy.index.isin(P.NORTH_EAST)], yoy[~yoy.index.isin(P.NORTH_EAST)]
    add("N1", "Growth by state", "North-East states in the test", 8, len(ne), None)
    add("N2", "Growth by state", "North-East lowest YoY (%)", 24, ne.min(), 0)
    add("N3", "Growth by state", "North-East highest YoY (%)", 43, ne.max(), 0)
    add("N4", "Growth by state", "Median YoY of the other states (%)", 18.7, rest.median(), 1)
    mwu = stats.mannwhitneyu(ne, rest, alternative="two-sided")
    add("N5", "Growth by state", "Mann-Whitney p, North-East vs rest", 1e-5, float(mwu.pvalue), kind="p")
    # ---- users and merchants (Q2 2026)
    add("U1", "Users vs merchants", "Registered users Q2 2026 (M)", 712, upm.users.sum() / 1e6, 0)
    add("U2", "Users vs merchants", "Registered merchants Q2 2026 (M)", 51, upm.merchants.sum() / 1e6, 0)
    add("U3", "Users vs merchants", "National users per merchant", 14, upm.users.sum() / upm.merchants.sum(), 0)
    u = upm["users_per_merchant"]
    add("U4", "Users vs merchants", "Ladakh users per merchant", 88, float(u["Ladakh"]), 0)
    add("U5", "Users vs merchants", "Lakshadweep users per merchant", 47, float(u["Lakshadweep"]), 0)
    add("U6", "Users vs merchants", "Meghalaya users per merchant", 45, float(u["Meghalaya"]), 0)
    add("U7", "Users vs merchants", "Delhi users per merchant", 11, float(u["Delhi"]), 0)
    add("U8", "Users vs merchants", "Uttar Pradesh users per merchant", 11, float(u["Uttar Pradesh"]), 0)
    add("U9", "Users vs merchants", "Three most merchant-starved states", "Ladakh, Lakshadweep, Meghalaya",
        ", ".join(sorted(u.head(3).index)), kind="text")
    # the guide's per-state figures reproduce for Q4 2025, not for the Q2 2026 it names
    u4 = upm25["users_per_merchant"]
    add("U4b", "Users vs merchants", "Ladakh users per merchant (Q4 2025)", 88, float(u4["Ladakh"]), 0)
    add("U5b", "Users vs merchants", "Lakshadweep users per merchant (Q4 2025)", 47, float(u4["Lakshadweep"]), 0)
    add("U6b", "Users vs merchants", "Meghalaya users per merchant (Q4 2025)", 45, float(u4["Meghalaya"]), 0)
    add("U7b", "Users vs merchants", "Delhi users per merchant (Q4 2025)", 11, float(u4["Delhi"]), 0)
    add("U8b", "Users vs merchants", "Uttar Pradesh users per merchant (Q4 2025)", 11, float(u4["Uttar Pradesh"]), 0)
    add("U9b", "Users vs merchants", "Three most merchant-starved states (Q4 2025)", "Ladakh, Lakshadweep, Meghalaya",
        ", ".join(sorted(u4.head(3).index)), kind="text")
    # ---- COVID
    v = q.set_index("period")["value_lc"]
    add("C1", "COVID", "Value Q1 2020 (Rs lakh crore)", 2.70, v["2020Q1"], 2)
    add("C2", "COVID", "Value Q2 2020 (Rs lakh crore)", 2.65, v["2020Q2"], 2)
    add("C3", "COVID", "Q3 2020 growth over Q2 2020 (%)", 48, (v["2020Q3"] / v["2020Q2"] - 1) * 100, 0)
    # ---- seasonality
    mean = qs.mean()
    add("Q1", "Seasonality", "Q4 share of annual value, 2021-2025 average (%)", 28.6, mean[4], 1)
    add("Q2", "Seasonality", "Q1 share of annual value, 2021-2025 average (%)", 21.6, mean[1], 1)
    anova = stats.f_oneway(*[qs[c] for c in qs])
    add("Q3", "Seasonality", "ANOVA p, quarter share", 1e-5, float(anova.pvalue), kind="p")
    # ---- ATV vs users per merchant (Spearman, 2025)
    atv25 = P.state_year(t).query("year == 2025").set_index("state")["atv"]
    d = pd.concat([atv25, upm25["users_per_merchant"]], axis=1, keys=["atv", "upm"]).dropna()
    rho, pv = stats.spearmanr(d["atv"], d["upm"])
    add("R1", "ATV vs merchants", "Spearman rho (ATV 2025 vs users per merchant)", 0.26, float(rho), 2)
    add("R2", "ATV vs merchants", "Spearman p", 0.13, float(pv), 2)
    # ---- data notes
    first = t["aggregated_merchant"].groupby("state")["period"].min()
    add("X1", "Data", "States whose merchant series starts in 2019", 3, int((first.dt.year == 2019).sum()), None)
    out = pd.DataFrame(rows)
    out["live"] = out["live"].astype(object)
    return out


def validation(t):
    """Section 5A of the guide: data-validation tests, returned as {name: (guide, live, ok)}."""
    V = {}
    guide_rows = {"aggregated_transaction": 3671, "aggregated_user": 1224, "aggregated_merchant": 1178,
                  "map_transaction": 26616, "map_user": 26622, "map_merchant": 24737,
                  "top_transaction": 10200, "top_user": 10200, "top_merchant": 9732}
    for k, g in guide_rows.items():
        V[f"rows {k}"] = (g, len(t[k]), g == len(t[k]))
    a = t["aggregated_transaction"].groupby(["state", "year", "quarter"])["count"].sum()
    m = t["map_transaction"].groupby(["state", "year", "quarter"])["count"].sum().reindex(a.index)
    V["district sum = state total (state-quarters, counts)"] = (1224, int((a == m).sum()), len(a) == 1224 and bool((a == m).all()))
    neg = sum(int((t[k].select_dtypes("number").drop(columns=["year", "quarter"]) < 0).sum().sum()) for k in t)
    V["negative counts or amounts"] = (0, neg, neg == 0)
    gaps = {k: quarter_gaps(t[k]) for k in ("aggregated_transaction", "aggregated_user", "aggregated_merchant", "map_transaction")}
    n_gaps = sum(len(v) for v in gaps.values())
    V["states with a gap between first and last quarter"] = (0, n_gaps, n_gaps == 0)
    unmatched = {P.geo_name(s) for s in t["map_transaction"]["state"].unique()} - P.geo_state_names()
    V["GeoJSON state names unmatched"] = (0, len(unmatched), not unmatched)
    dup = sum(int(t[k].drop(columns=["period", "state_slug"]).duplicated().sum()) for k in t)
    V["exact duplicate rows"] = (0, dup, dup == 0)
    return V


def profile_checks(t):
    """Compare DATA_PROFILE.md (rows, columns, duplicates, unique and non-null per column) with the raw CSVs."""
    text = (P.ROOT / "DATA_PROFILE.md").read_text(encoding="utf-8")
    out = []
    for block in re.split(r"\n### ", text)[1:]:
        name = re.match(r"`(\w+)\.csv`", block).group(1)
        raw = pd.read_csv(P.DATA / f"{name}.csv")
        rows, cols = map(lambda s: int(s.replace(",", "")), re.search(r"\*\*([\d,]+) rows × (\d+) columns\*\*", block).groups())
        dups = int(re.search(r"Exact duplicate rows: \*\*(\d+)\*\*", block).group(1))
        out.append((name, "rows", rows, len(raw)))
        out.append((name, "columns", cols, raw.shape[1]))
        out.append((name, "exact duplicate rows", dups, int(raw.duplicated().sum())))
        for m in re.finditer(r"^\| \d+ \| `(\w+)` \| \w+ \| ([\d,]+) \| [\d.]+ \| ([\d,]+) \|", block, re.M):
            col, nn, uq = m.group(1), int(m.group(2).replace(",", "")), int(m.group(3).replace(",", ""))
            out.append((name, f"{col}: non-null", nn, int(raw[col].notna().sum())))
            out.append((name, f"{col}: unique", uq, int(raw[col].nunique())))
    df = pd.DataFrame(out, columns=["table", "item", "guide", "live"])
    df["status"] = np.where(df.guide == df.live, "match", "differs")
    return df


def key_numbers(t, F):
    y, q = F["y"], F["q"]
    k = {
        "value_2018_lc": y.value_lc[2018], "value_2025_lc": y.value_lc[2025], "value_h1_2026_lc": y.value_lc[2026],
        "count_2018_bn": y.count_bn[2018], "count_2025_bn": y.count_bn[2025],
        "value_cagr_pct": P.cagr(y.value_lc[2018], y.value_lc[2025], 7) * 100,
        "count_cagr_pct": P.cagr(y.count_bn[2018], y.count_bn[2025], 7) * 100,
        "atv_2020": y.atv[2020], "atv_2025": y.atv[2025],
        "retail_share_2018": F["mix"].loc[2018, "Retail"], "retail_share_2025": F["mix"].loc[2025, "Retail"],
        "p2p_share_2018": F["mix"].loc[2018, "P2P"], "p2p_share_2025": F["mix"].loc[2025, "P2P"],
        "top10_district_share_2025": P.top_n_share(F["d25"], 10),
        "users_q2_2026_m": F["upm_26q2"].users.sum() / 1e6, "merchants_q2_2026_m": F["upm_26q2"].merchants.sum() / 1e6,
        "loglinear_growth_pct": P.loglinear_growth(q)[0] * 100,
    }
    return {a: float(b) for a, b in k.items()}


def main():
    t = P.load_all()
    F = facts(t)
    RESULTS.mkdir(exist_ok=True)
    c = build_checks(t, F)
    c.to_csv(RESULTS / "guide_checks.csv", index=False)
    pc = profile_checks(t)
    pc.to_csv(RESULTS / "profile_checks.csv", index=False)
    V = validation(t)
    pd.DataFrame([(k, g, l, "match" if ok else "differs") for k, (g, l, ok) in V.items()],
                 columns=["test", "guide", "live", "status"]).to_csv(RESULTS / "validation_tests.csv", index=False)
    (RESULTS / "key_numbers.json").write_text(json.dumps(key_numbers(t, F), indent=2))
    print(c.status.value_counts().to_string())
    print("profile:", pc.status.value_counts().to_dict(), " validation:", {k: ok for k, (_, _, ok) in V.items()})
    print(c[c.status != "match"][["id", "claim", "guide", "live", "status"]].to_string())


if __name__ == "__main__":
    main()
