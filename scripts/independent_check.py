"""Independent re-computation of the headline numbers with the standard library only.

No pandas, numpy, scipy or SQL: just csv + dicts. The results are compared with what the pandas pipeline
(checks.py) wrote to results/guide_checks.csv. Writes results/independent_check.csv and exits 1 on a mismatch.
"""
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NE = {"arunachal-pradesh", "assam", "manipur", "meghalaya", "mizoram", "nagaland", "sikkim", "tripura"}


def rows(name):
    with open(ROOT / "data" / f"{name}.csv", newline="") as f:
        yield from csv.DictReader(f)


def slug(s):
    return s.replace("-", " ").title()


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return num / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5


def main():
    amt_y, cnt_y = defaultdict(float), defaultdict(float)
    amt_q = defaultdict(float)
    st_y = defaultdict(float)          # (state, year) -> amount
    st_cnt25 = defaultdict(float)
    dist25 = defaultdict(float)        # (state, district) -> amount in 2025
    for r in rows("map_transaction"):
        y, q, a, c = int(r["year"]), int(r["quarter"]), float(r["amount"]), int(r["count"])
        amt_y[y] += a
        cnt_y[y] += c
        amt_q[(y, q)] += a
        st_y[(r["state"], y)] += a
        if y == 2025:
            st_cnt25[r["state"]] += c
            dist25[(r["state"], r["district"])] += a
    mixc = defaultdict(float)
    for r in rows("aggregated_transaction"):
        mixc[(int(r["year"]), r["transaction_type"])] += int(r["count"])
    users, merch = {}, {}
    for r in rows("aggregated_user"):
        users[(r["state"], int(r["year"]), int(r["quarter"]))] = int(r["registered_count"])
    for r in rows("aggregated_merchant"):
        merch[(r["state"], int(r["year"]), int(r["quarter"]))] = int(r["registered_count"])

    out = {}
    v = {y: amt_y[y] / 1e12 for y in amt_y}
    n = {y: cnt_y[y] / 1e9 for y in cnt_y}
    out["G1"], out["G2"], out["G7"] = v[2018], v[2025], v[2026]
    out["G3"] = ((v[2025] / v[2018]) ** (1 / 7) - 1) * 100
    out["G4"], out["G5"] = n[2018], n[2025]
    out["G6"] = ((n[2025] / n[2018]) ** (1 / 7) - 1) * 100
    out["G9"] = max(amt_y[y] / cnt_y[y] for y in amt_y)
    out["G10"] = amt_y[2025] / cnt_y[2025]
    share = lambda y, t: 100 * mixc[(y, t)] / sum(mixc[(y, k)] for k in ("P2P", "Retail", "Utility"))
    out["M1"], out["M2"], out["M4"], out["M5"] = share(2018, "Retail"), share(2025, "Retail"), share(2018, "P2P"), share(2025, "P2P")
    out["M7"] = max(share(y, "Utility") for y in range(2018, 2027))
    tot25 = sum(st_y[(s, 2025)] for s in {k[0] for k in st_y})
    for i, name in enumerate(["maharashtra", "karnataka", "telangana", "andhra-pradesh", "uttar-pradesh"], 1):
        out[f"S{i}"] = 100 * st_y[(name, 2025)] / tot25
    top = sorted(dist25.items(), key=lambda kv: -kv[1])
    d_total = sum(dist25.values())
    out["D1"] = dict(dist25)[("karnataka", "bengaluru urban district")] / 1e12
    out["D2"] = dict(dist25)[("maharashtra", "pune district")] / 1e12
    out["D4"] = 100 * sum(a for _, a in top[:10]) / d_total
    out["D5"] = len(dist25)
    states = sorted({k[0] for k in st_y})
    yoy = {s: 100 * (st_y[(s, 2025)] / st_y[(s, 2024)] - 1) for s in states}
    out["Y1"], out["Y5"] = yoy["meghalaya"], yoy["rajasthan"]
    ne = [yoy[s] for s in states if s in NE]
    rest = [yoy[s] for s in states if s not in NE]
    out["N2"], out["N3"], out["N4"] = min(ne), max(ne), statistics.median(rest)
    U = sum((1.0 if a > b else 0.5 if a == b else 0.0) for a in ne for b in rest)   # Mann-Whitney U (NE > rest)
    out["U1"] = sum(users[(s, 2026, 2)] for s in states) / 1e6
    out["U2"] = sum(merch[(s, 2026, 2)] for s in states) / 1e6
    out["U3"] = out["U1"] / out["U2"]
    out["U4"] = users[("ladakh", 2026, 2)] / merch[("ladakh", 2026, 2)]
    out["U4b"] = users[("ladakh", 2025, 4)] / merch[("ladakh", 2025, 4)]
    out["C1"], out["C2"] = amt_q[(2020, 1)] / 1e12, amt_q[(2020, 2)] / 1e12
    out["C3"] = (amt_q[(2020, 3)] / amt_q[(2020, 2)] - 1) * 100
    qs = {q: [] for q in (1, 2, 3, 4)}
    for y in range(2021, 2026):
        tot = sum(amt_q[(y, q)] for q in qs)
        for q in qs:
            qs[q].append(100 * amt_q[(y, q)] / tot)
    out["Q1"], out["Q2"] = sum(qs[4]) / 5, sum(qs[1]) / 5
    atv = [st_y[(s, 2025)] / st_cnt25[s] for s in states]
    upm = [users[(s, 2025, 4)] / merch[(s, 2025, 4)] for s in states]
    out["R1"] = pearson(ranks(atv), ranks(upm))
    # log-linear trend of national quarterly value (normal equations)
    qv = [amt_q[k] for k in sorted(amt_q)]
    import math
    ys = [math.log(x) for x in qv]
    xs = list(range(len(ys)))
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    trend = (math.exp(4 * slope) - 1) * 100

    import pandas as pd   # only to read the pipeline's own result table, not to compute anything
    checks = pd.read_csv(ROOT / "results" / "guide_checks.csv").set_index("id")["live"]
    import json
    key = json.loads((ROOT / "results" / "key_numbers.json").read_text())
    table = []
    for cid, val in out.items():
        pipe = float(checks[cid])
        table.append((cid, val, pipe, abs(val - pipe), abs(val - pipe) <= max(6e-5, 1e-6 * abs(val))))
    table.append(("loglinear growth %", trend, key["loglinear_growth_pct"], abs(trend - key["loglinear_growth_pct"]),
                  abs(trend - key["loglinear_growth_pct"]) < 1e-6))
    table.append(("Mann-Whitney U (NE vs rest)", U, 213.0, abs(U - 213.0), U == 213.0))
    df = pd.DataFrame(table, columns=["item", "independent", "pipeline", "abs_diff", "ok"])
    df.to_csv(ROOT / "results" / "independent_check.csv", index=False)
    print(f"independent check: {int(df.ok.sum())} of {len(df)} agree")
    bad = df[~df.ok]
    if len(bad):
        print(bad.to_string())
        sys.exit(1)


if __name__ == "__main__":
    main()
