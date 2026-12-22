"""Build every picture in images/ from the data. Run: python scripts/make_figures.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from plotting import *  # noqa: F401,F403
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import cm
from matplotlib.colors import LogNorm, Normalize, PowerNorm
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import FuncFormatter
import textwrap

from scipy import stats

import checks as C
import phonepe as P

t = P.load_all()
F = C.facts(t)
y, q, mix = F["y"], F["q"], F["mix"]
q["x"] = q["year"] + (q["quarter"] - 1) / 4
EXTRA = {}
plain = FuncFormatter(lambda v, _: f"{v:g}")
SHORT = {"Dadra & Nagar Haveli & Daman & Diu": "DNH & Daman & Diu", "Andaman & Nicobar Islands": "Andaman & Nicobar"}


def short(name):
    return SHORT.get(name, name)


def covid_span(ax):
    ax.axvspan(2020.0, 2020.75, color="#e5e7eb", alpha=0.8, lw=0)


# ------------------------------------------------------------------ 02 growth
def fig_growth():
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.2), gridspec_kw={"width_ratios": [1.15, 1.15, 1]})
    cagr_v = P.cagr(y.value_lc[2018], y.value_lc[2025], 7) * 100
    cagr_c = P.cagr(y.count_bn[2018], y.count_bn[2025], 7) * 100
    for ax, col, color, title, unit in [(axes[0], "value_lc", C_P2P, "Transaction value per quarter", "Rs lakh crore (log scale)"),
                                         (axes[1], "count", C_RETAIL, "Transaction count per quarter", "transactions (log scale)")]:
        ax.semilogy(q.x, q[col], color=color, lw=2.6, marker="o", ms=3.5)
        covid_span(ax)
        g, r2, slope, icpt = P.loglinear_growth(q, "amount" if col == "value_lc" else "count")
        xi = np.arange(len(q))
        ax.semilogy(q.x, np.exp(icpt + slope * xi) / (1e12 if col == "value_lc" else 1), color=C_GREY, ls="--", lw=1.3,
                    label=f"log-linear trend: {g * 100:.0f}% a year (R2 {r2:.2f})")
        ax.set_title(title)
        ax.set_ylabel(unit)
        ax.set_xlabel("year")
        ax.legend(loc="upper left", frameon=False, fontsize=9.5)
        if col == "count":
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v / 1e9:g} bn" if v >= 1e9 else f"{v / 1e6:g} M"))
        else:
            ax.yaxis.set_major_formatter(plain)
    axes[0].annotate(f"2018 to 2025:\n{y.value_lc[2018]:.1f} -> {y.value_lc[2025]:.1f} lakh crore\nCAGR {cagr_v:.0f}%",
                     xy=(2024.9, q[q.year == 2025].value_lc.iloc[-1]), xytext=(2021.3, 0.3), fontsize=10.5,
                     arrowprops=dict(arrowstyle="->", color=C_GREY))
    axes[1].annotate(f"2018 to 2025:\n{y.count_bn[2018]:.1f} bn -> {y.count_bn[2025]:.1f} bn\nCAGR {cagr_c:.0f}%",
                     xy=(2024.9, q[q.year == 2025]["count"].iloc[-1]), xytext=(2021.3, 6e8), fontsize=10.5,
                     arrowprops=dict(arrowstyle="->", color=C_GREY))
    full = y.loc[2018:2025]
    gr = (full.value_lc.pct_change() * 100).dropna()
    ax = axes[2]
    ax.bar(gr.index, gr.values, color=C_P2P, width=0.65)
    for xi, v in gr.items():
        ax.text(xi, v + 12, f"{v:.0f}%", ha="center", fontsize=9.5)
    ax.set_title("Year-on-year growth of value")
    ax.set_ylabel("% growth")
    ax.set_ylim(0, gr.max() * 1.15)
    ax.set_xticks(gr.index)
    ax.grid(axis="x", visible=False)
    EXTRA["yoy_value_growth_pct"] = {int(k): float(v) for k, v in gr.items()}
    fig.suptitle(f"Growth: from Rs {y.value_lc[2018]:.1f} to Rs {y.value_lc[2025]:.0f} lakh crore a year in seven years, and slowing", x=0.01, ha="left",
                 fontsize=15, fontweight="bold", y=1.02)
    fig.text(0.01, 0.955, "Grey band = COVID-19 lockdown quarters 2020 Q1-Q3. Dashed line = least-squares trend of ln(value) on quarter.",
             fontsize=10, color=C_GREY)
    save(fig, "02_growth_value_count.png")


# ------------------------------------------------------------------ 03 mix
def fig_mix():
    fig, ax = plt.subplots(figsize=(11, 6))
    yrs = mix.index.to_numpy()
    ax.stackplot(yrs, mix["P2P"], mix["Retail"], mix["Utility"], colors=[C_P2P, C_RETAIL, C_UTIL], alpha=0.95)
    for name, col, dark in [("P2P", "P2P", False), ("Retail (merchants)", "Retail", False), ("Utility", "Utility", True)]:
        pass
    ax.text(2020.0, 22, "P2P transfers", color="white", fontsize=13, fontweight="bold", ha="center")
    ax.text(2022.2, 68, "Retail (merchant) payments", color="white", fontsize=13, fontweight="bold", ha="center")
    ax.text(mix.Utility.idxmax(), 100 - mix.Utility.max() / 2, f"Utility {mix.Utility.max():.0f}%\n({int(mix.Utility.idxmax())} peak)", ha="center", va="center", fontsize=9.5, color=C_INK, fontweight="bold")
    xpos = {2018: 2018.28, 2025: 2025.0, 2026: 2025.72}
    for yr in (2018, 2025, 2026):
        ax.text(xpos[yr], mix.loc[yr, "P2P"] / 2, f"{mix.loc[yr, 'P2P']:.0f}%", color="white", ha="center", va="center", fontweight="bold")
        ax.text(xpos[yr], mix.loc[yr, "P2P"] + mix.loc[yr, "Retail"] / 2, f"{mix.loc[yr, 'Retail']:.0f}%", color="white", ha="center",
                va="center", fontweight="bold")
    ax.set_xlim(2018, 2026)
    ax.set_ylim(0, 100)
    ax.set_xticks(yrs)
    ax.set_xticklabels([str(v) if v < 2026 else "2026\n(H1)" for v in yrs])
    ax.set_ylabel("share of transaction count (%)")
    ax.set_title(f"Merchant payments pulled away from P2P: the lead grew from {mix.loc[2018, 'Retail'] - mix.loc[2018, 'P2P']:.0f} to {mix.loc[2025, 'Retail'] - mix.loc[2025, 'P2P']:.0f} points")
    ax.grid(False)
    save(fig, "03_payment_mix.png")


# ------------------------------------------------------------------ 04 choropleth of value
def fig_map_value():
    s = F["state25"].copy()
    s["lc"] = s["amount"] / P.LAKH_CRORE
    vals = {P.geo_name(a): b for a, b in zip(s.state, s.lc)}
    fig = plt.figure(figsize=(14, 7.6))
    gs = GridSpec(1, 2, width_ratios=[1.7, 1], wspace=0.05)
    ax = fig.add_subplot(gs[0])
    norm = PowerNorm(0.5, vmin=0, vmax=s.lc.max())
    pc = draw_map(ax, vals, "YlGnBu", norm)
    cb = fig.colorbar(pc, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, shrink=0.75, ticks=[0, 1, 5, 10, 15])
    cb.set_label("2025 transaction value (Rs lakh crore)")
    ax.set_title("Where the money moved in 2025", loc="left")
    ax2 = fig.add_subplot(gs[1])
    top = s.head(12).iloc[::-1]
    ax2.barh(top.state, top.lc, color=cm.YlGnBu(norm(top.lc.values)), edgecolor="#1f2937", linewidth=0.3)
    for i, (v, sh) in enumerate(zip(top.lc, top.share_pct)):
        ax2.text(v + 0.3, i, f"{v:.1f}  ({sh:.1f}%)", va="center", fontsize=10)
    ax2.set_xlim(0, top.lc.max() * 1.3)
    ax2.set_title("Top 12 states: Rs lakh crore (share of India)")
    ax2.grid(axis="y", visible=False)
    fig.text(0.02, 0.02, "Small territories (Delhi, Chandigarh, Lakshadweep, Puducherry) are barely visible on the map; see the bars.",
             fontsize=8.5, color=C_GREY)
    save(fig, "04_choropleth_value_2025.png")


# ------------------------------------------------------------------ 05 top states and districts
def fig_top():
    s = F["state25"].head(10).iloc[::-1]
    d = F["d25"].head(10).iloc[::-1]
    fig, axes = plt.subplots(1, 2, figsize=(16.5, 5.8), gridspec_kw={"wspace": 0.7})
    axes[0].barh(s.state, s.amount / P.LAKH_CRORE, color=C_P2P)
    for i, (v, sh) in enumerate(zip(s.amount / P.LAKH_CRORE, s.share_pct)):
        axes[0].text(v + 0.25, i, f"{v:.1f}  ({sh:.1f}%)", va="center", fontsize=10)
    axes[0].set_xlim(0, (s.amount / P.LAKH_CRORE).max() * 1.4)
    axes[0].set_title("Top 10 states, 2025")
    axes[0].set_xlabel("Rs lakh crore (share of India)")
    labels = [f"{a} ({b})" for a, b in zip(d.district, d.state)]
    axes[1].barh(labels, d.value_lc, color=C_RETAIL)
    share = d.amount / F["d25"].amount.sum() * 100
    for i, (v, sh) in enumerate(zip(d.value_lc, share)):
        axes[1].text(v + 0.06, i, f"{v:.2f}  ({sh:.1f}%)", va="center", fontsize=10)
    axes[1].set_xlim(0, d.value_lc.max() * 1.4)
    axes[1].set_title(f"Top 10 districts of {len(F['d25'])}, 2025")
    axes[1].set_xlabel("Rs lakh crore (share of India)")
    for a in axes:
        a.grid(axis="y", visible=False)
    top10 = P.top_n_share(F["d25"], 10)
    fig.suptitle(f"Concentration: the top 10 districts carry {top10:.0f}% of value; Bengaluru Urban alone is {d.value_lc.iloc[-1] / d.value_lc.iloc[-2]:.1f}x the runner-up",
                 x=0.01, ha="left", fontsize=14, fontweight="bold", y=1.03)
    save(fig, "05_top_states_districts.png")


# ------------------------------------------------------------------ 06 district treemap
def fig_treemap():
    d = F["d25"]
    n = 40
    top, rest = d.head(n), d.iloc[n:]
    vals = list(top.amount)
    rects = squarify(vals, 0, 0, 100, 60)
    states = list(top.state.value_counts().index)
    pal = plt.get_cmap("tab20")
    col = {s: pal(i % 20) for i, s in enumerate(states)}
    fig, ax = plt.subplots(figsize=(15, 8.2))
    for i, (x, yy, w, h) in enumerate(rects):
        is_rest = i == n
        color = "#d1d5db" if is_rest else col[top.state.iloc[i]]
        ax.add_patch(plt.Rectangle((x, yy), w, h, facecolor=color, edgecolor="white", linewidth=1.5))
        if is_rest:
            lab = f"All other {len(rest)} districts\n{rest.amount.sum() / P.LAKH_CRORE:.1f} lakh crore ({rest.amount.sum() / d.amount.sum() * 100:.0f}%)"
            fs = 12
        else:
            lines = textwrap.wrap(top.district.iloc[i], 11, break_long_words=False) or [""]
            lab = "\n".join(lines) + f"\n{top.value_lc.iloc[i]:.2f}"
            fs = min(12, w * 8.8 / (0.66 * max(max(len(s_) for s_ in lines), 5)), h * 8.4 / (1.35 * (len(lines) + 1)))
        if fs >= 6:
            ax.text(x + w / 2, yy + h / 2, lab, ha="center", va="center", fontsize=fs, color="#111827")
    ax.set_xlim(0, 100)
    ax.set_ylim(60, 0)
    ax.axis("off")
    ax.grid(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=col[s]) for s in states]
    ax.legend(handles, states, ncol=1, loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=10, title="State")
    ax.set_title(f"Where 2025 value sits: the 40 biggest districts (area = value, Rs lakh crore in the tiles), coloured by state - {top.amount.sum() / d.amount.sum() * 100:.0f}% of India")
    save(fig, "06_district_treemap_2025.png")


# ------------------------------------------------------------------ 07 YoY diverging bars
def fig_yoy():
    yo = F["yoy"]
    nat = (y.value_lc[2025] / y.value_lc[2024] - 1) * 100
    d = (yo - nat).sort_values()
    ne, rest = yo[yo.index.isin(P.NORTH_EAST)], yo[~yo.index.isin(P.NORTH_EAST)]
    p = stats.mannwhitneyu(ne, rest, alternative="two-sided").pvalue
    EXTRA["yoy"] = {"national_pct": float(nat), "ne_median": float(ne.median()), "rest_median": float(rest.median()), "mwu_p": float(p)}
    fig, ax = plt.subplots(figsize=(11.5, 10.5))
    ax.barh(range(len(d)), d.values, color=[C_POS if v > 0 else C_NEG for v in d.values])
    for i, (s, v) in enumerate(d.items()):
        ax.text(v + (0.5 if v >= 0 else -0.5), i, f"{yo[s]:+.1f}%", va="center", ha="left" if v >= 0 else "right", fontsize=9)
    ax.set_yticks(range(len(d)))
    ax.set_yticklabels([f"{s} (NE)" if s in P.NORTH_EAST else s for s in d.index], fontsize=10)
    for lbl in ax.get_yticklabels():
        if "(NE)" in lbl.get_text():
            lbl.set_color(C_NE)
            lbl.set_fontweight("bold")
    ax.axvline(0, color=C_INK, lw=1)
    ax.set_xlim(d.min() - 6, d.max() + 7)
    ax.set_xlabel(f"percentage points above (+) or below (-) the all-India 2025 growth of {nat:.1f}%")
    ax.set_title("2025 growth by state, relative to India as a whole", pad=30)
    ax.grid(axis="y", visible=False)
    ax.text(0.99, 0.04, f"North-East (NE) median {ne.median():+.1f}%\nother states median {rest.median():+.1f}%\nMann-Whitney p = {p:.1e}",
            transform=ax.transAxes, ha="right", fontsize=10.5, bbox=dict(boxstyle="round", fc="#f3f4f6", ec="none"))
    ax.text(0, 1.012, "Labels show each state's own year-on-year value growth, 2024 to 2025.", transform=ax.transAxes, fontsize=10, color=C_GREY)
    save(fig, "07_yoy_growth_by_state.png")


# ------------------------------------------------------------------ 08 ATV
def fig_atv():
    sy = P.state_year(t)
    a25 = sy[sy.year == 2025].set_index("state")["atv"].sort_values()
    fig = plt.figure(figsize=(15.5, 8.8))
    gs = GridSpec(1, 2, width_ratios=[1, 1.15], wspace=0.28)
    ax = fig.add_subplot(gs[0])
    ya = y.loc[2018:2025]
    ax.plot(ya.index, ya.atv, color=C_P2P, lw=2.8, marker="o")
    ax.plot([2025, 2026], [y.atv[2025], y.atv[2026]], color=C_P2P, lw=2, ls=":", marker="o", mfc="white")
    ax.annotate(f"peak Rs {y.atv.max():,.0f}\n({int(y.atv.idxmax())})", xy=(y.atv.idxmax(), y.atv.max()), xytext=(2018.1, 1750), fontsize=10.5,
                arrowprops=dict(arrowstyle="->", color=C_GREY))
    ax.annotate(f"Rs {y.atv[2025]:,.0f}\n(2025)", xy=(2025, y.atv[2025]), xytext=(2023.5, 1000), fontsize=10.5, arrowprops=dict(arrowstyle="->", color=C_GREY))
    ax.text(2026, y.atv[2026] - 90, f"2026 H1\nRs {y.atv[2026]:,.0f}", ha="center", fontsize=9.5, va="top")
    ax.set_ylim(900, 1950)
    ax.set_xticks(range(2018, 2027))
    ax.set_xticklabels([str(v) for v in range(2018, 2026)] + ["2026\nH1"])
    ax.set_ylabel("average transaction value (Rs)")
    ax.set_title("Average ticket size over time")
    ax2 = fig.add_subplot(gs[1])
    nat = y.atv[2025]
    cols = [C_ACCENT if v >= a25.quantile(0.9) else (C_RETAIL if v <= a25.quantile(0.1) else "#9ca3af") for v in a25.values]
    ax2.barh(a25.index, a25.values, color=cols)
    ax2.axvline(nat, color=C_INK, ls="--", lw=1.2)
    ax2.text(nat + 25, 1.5, f"India {nat:,.0f}", fontsize=9.5)
    for i, v in enumerate(a25.values):
        ax2.text(v + 15, i, f"{v:,.0f}", va="center", fontsize=8.5, bbox=dict(fc="white", ec="none", pad=0.6))
    ax2.set_xlim(0, a25.max() * 1.1)
    ax2.set_xlabel("Rs per transaction, 2025")
    ax2.set_title("Average ticket size by state, 2025")
    ax2.tick_params(axis="y", labelsize=9)
    ax2.grid(axis="y", visible=False)
    fig.suptitle("Smaller tickets, more everyday use: the average payment fell from its 2020 peak", x=0.01, ha="left", fontsize=15, fontweight="bold", y=0.97)
    save(fig, "08_atv_trend_and_states.png")


# ------------------------------------------------------------------ 09 users and merchants
def fig_users():
    au, am = t["aggregated_user"], t["aggregated_merchant"]
    u = au.groupby(["year", "quarter"])["registered_count"].sum().reset_index()
    m = am.groupby(["year", "quarter"])["registered_count"].sum().reset_index()
    for d in (u, m):
        d["x"] = d.year + (d.quarter - 1) / 4
    upm = F["upm_26q2"]["users_per_merchant"]
    nat = F["upm_26q2"].users.sum() / F["upm_26q2"].merchants.sum()
    fig = plt.figure(figsize=(15.5, 7.2))
    gs = GridSpec(1, 2, width_ratios=[1, 1.05], wspace=0.55)
    ax = fig.add_subplot(gs[0])
    ax.semilogy(u.x, u.registered_count / 1e6, color=C_P2P, lw=2.6)
    ax.semilogy(m.x, m.registered_count / 1e6, color=C_RETAIL, lw=2.6)
    ax.text(2022.3, 120, "registered users", color=C_P2P, fontweight="bold")
    ax.text(2022.3, 8, "registered merchants", color=C_RETAIL, fontweight="bold")
    ax.text(u.x.iloc[-1], u.registered_count.iloc[-1] / 1e6 * 1.12, f"{u.registered_count.iloc[-1] / 1e6:.0f} M", ha="right", color=C_P2P, fontweight="bold")
    ax.text(m.x.iloc[-1], m.registered_count.iloc[-1] / 1e6 * 1.12, f"{m.registered_count.iloc[-1] / 1e6:.0f} M", ha="right", color=C_RETAIL, fontweight="bold")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g} M"))
    ax.set_title("Registered users and merchants (sum of states)")
    ax.set_ylabel("millions (log scale)")
    ax.set_xlabel("year")
    first = am.groupby("state")["period"].min()
    ax.text(0.98, 0.03, f"Merchant series starts in 2018 Q1 for {(first == pd.Period('2018Q1')).sum()} states\nand by {first.max()} for all {len(first)}.", transform=ax.transAxes, fontsize=9, color=C_GREY, va="bottom", ha="right")
    ax2 = fig.add_subplot(gs[1])
    top, bot = upm.head(10), upm.tail(8)
    pos = list(range(len(top))) + [len(top) + 1 + i for i in range(len(bot))]
    vals = list(top.values) + list(bot.values)
    names = [short(n) for n in list(top.index) + list(bot.index)]
    ax2.barh(pos, vals, color=[C_ACCENT] * len(top) + [C_POS] * len(bot))
    ax2.set_yticks(pos)
    ax2.set_yticklabels(names, fontsize=10)
    ax2.invert_yaxis()
    for p_, v in zip(pos, vals):
        ax2.text(v + 0.8, p_, f"{v:.0f}", va="center", fontsize=9.5, bbox=dict(fc="white", ec="none", pad=0.4))
    ax2.axvline(nat, color=C_INK, ls="--", lw=1.2)
    ax2.text(nat + 1, len(top) + 0.2, f"India {nat:.0f}", fontsize=9.5, va="center", bbox=dict(fc="white", ec="none", pad=0.5))
    ax2.set_xlabel("registered users per registered merchant, Q2 2026")
    ax2.set_title("Where merchants lag users (red) and where they keep up (green)")
    ax2.grid(axis="y", visible=False)
    save(fig, "09_users_vs_merchants.png")


# ------------------------------------------------------------------ 10 COVID
def fig_covid():
    s = q.set_index("period")["value_lc"]
    pre = s["2019Q1":"2020Q1"]
    xi = np.arange(len(pre))
    slope, icpt = np.polyfit(xi, np.log(pre.values), 1)
    win = s["2019Q1":"2021Q1"]
    trend = pd.Series(np.exp(icpt + slope * np.arange(len(win))), index=win.index)
    gaps = {str(p): float((s[p] / trend[p] - 1) * 100) for p in ("2020Q2", "2020Q3", "2020Q4", "2021Q1")}
    EXTRA["covid"] = {"fit_window": "2019Q1-2020Q1", "gap_vs_trend_pct": gaps,
                      "q3_vs_q2_pct": float((s["2020Q3"] / s["2020Q2"] - 1) * 100), "q2_vs_q1_pct": float((s["2020Q2"] / s["2020Q1"] - 1) * 100)}
    fig, ax = plt.subplots(figsize=(12, 6.2))
    colors = ["#9ca3af" if str(p) <= "2020Q1" else (C_ACCENT if str(p) in ("2020Q2", "2020Q3") else C_P2P) for p in win.index]
    ax.bar(range(len(win)), win.values, color=colors, width=0.72)
    ax.plot(range(len(win)), trend.values, color=C_INK, ls="--", lw=1.8, label="pre-COVID trend (log-linear fit on 2019 Q1 - 2020 Q1)")
    for i, p in enumerate(win.index):
        ax.text(i, win.iloc[i] + 0.12, f"{win.iloc[i]:.2f}", ha="center", fontsize=9.5, bbox=dict(fc="white", ec="none", pad=0.5))
        if str(p) in gaps:
            ax.text(i, 0.25, f"{gaps[str(p)]:+.0f}%\nvs trend", ha="center", fontsize=9, color="white", fontweight="bold", va="bottom")
    ax.set_xticks(range(len(win)))
    ax.set_xticklabels([f"{p.year}\nQ{p.quarter}" for p in win.index])
    ax.set_ylabel("quarterly transaction value (Rs lakh crore)")
    ax.legend(loc="upper left", frameon=False)
    ax.set_title(f"COVID-19: value stalled in 2020 Q2 ({EXTRA['covid']['q2_vs_q1_pct']:+.1f}%), then jumped {EXTRA['covid']['q3_vs_q2_pct']:+.1f}% in Q3", pad=10)
    ax.grid(axis="x", visible=False)
    save(fig, "10_covid_vs_trend.png")


# ------------------------------------------------------------------ 11 seasonality
def fig_season():
    qs = F["qshare"]
    si = F["sidx"]
    si = si[(si.index.year >= 2021) & (si.index.year <= 2025)]
    p1 = stats.f_oneway(*[qs[c] for c in qs]).pvalue
    p2 = stats.f_oneway(*[si[si.quarter == k]["ratio"] for k in (1, 2, 3, 4)]).pvalue
    EXTRA["season"] = {"mean_share_pct": {int(k): float(v) for k, v in qs.mean().items()}, "anova_p_share": float(p1),
                       "seasonal_index_mean": {int(k): float(si[si.quarter == k].ratio.mean()) for k in (1, 2, 3, 4)}, "anova_p_detrended": float(p2)}
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.6))
    ax = axes[0]
    mean = qs.mean()
    ax.bar(mean.index, mean.values, color=[C_P2P, C_P2P, C_P2P, C_ACCENT], width=0.6)
    for k in qs.columns:
        ax.scatter([k] * len(qs), qs[k], color="white", edgecolor=C_INK, s=34, zorder=3)
    for k, v in mean.items():
        ax.text(k, 1.5, f"{v:.1f}%", ha="center", fontweight="bold", color="white")
    ax.axhline(25, color=C_GREY, ls="--", lw=1)
    ax.text(0.6, 25.5, "even split 25%", fontsize=9, color=C_GREY)
    ax.set_xticks([1, 2, 3, 4])
    ax.set_xticklabels(["Q1", "Q2", "Q3", "Q4"])
    ax.set_ylim(0, 35)
    ax.set_ylabel("share of the year's value (%)")
    ax.set_title("Raw: share of annual value by quarter, 2021-2025")
    ax.text(0.02, 0.96, f"dots = single years\nANOVA p = {p1:.1e}", transform=ax.transAxes, va="top", fontsize=9.5)
    ax.grid(axis="x", visible=False)
    ax = axes[1]
    for k in (1, 2, 3, 4):
        r = si[si.quarter == k]["ratio"]
        ax.scatter([k] * len(r), r, color="white", edgecolor=C_INK, s=34, zorder=3)
        ax.plot([k - 0.28, k + 0.28], [r.mean()] * 2, color=C_ACCENT if k == 4 else C_P2P, lw=4)
        ax.text(k, 0.895, f"mean {r.mean():.3f}", ha="center", fontweight="bold")
    ax.axhline(1, color=C_GREY, ls="--", lw=1)
    ax.set_ylim(0.88, 1.04)
    ax.set_xticks([1, 2, 3, 4])
    ax.set_xticklabels(["Q1", "Q2", "Q3", "Q4"])
    ax.set_ylabel("quarter / centred 4-quarter moving average")
    ax.set_title("De-trended: seasonal index, 2021-2025")
    ax.text(0.02, 0.96, f"ANOVA p = {p2:.1e}", transform=ax.transAxes, va="top", fontsize=9.5)
    ax.grid(axis="x", visible=False)
    verdict = "no significant seasonality once the trend is removed" if p2 > 0.05 else "a seasonal pattern survives de-trending"
    fig.suptitle(f"Q4 holds {mean[4]:.1f}% of a year's value vs {mean[1]:.1f}% for Q1, but that is trend growth: {verdict}", x=0.01, ha="left", fontsize=14, fontweight="bold", y=1.02)
    save(fig, "11_seasonality.png")


# ------------------------------------------------------------------ 12 map users per merchant
def fig_map_upm():
    upm = F["upm_26q2"]
    vals = {P.geo_name(s): v for s, v in upm["users_per_merchant"].items()}
    norm = LogNorm(vmin=10, vmax=100)
    fig = plt.figure(figsize=(14, 7.6))
    gs = GridSpec(1, 2, width_ratios=[1.7, 1], wspace=0.2)
    ax = fig.add_subplot(gs[0])
    pc = draw_map(ax, vals, "YlOrRd", norm)
    cb = fig.colorbar(pc, ax=ax, orientation="horizontal", fraction=0.04, pad=0.02, shrink=0.75, ticks=[10, 20, 50, 100])
    cb.ax.set_xticklabels(["10", "20", "50", "100"])
    cb.ax.minorticks_off()
    cb.set_label("registered users per registered merchant, Q2 2026 (log scale)")
    ax.set_title("Where merchant acceptance lags user adoption", loc="left")
    ax2 = fig.add_subplot(gs[1])
    top = upm.head(10)["users_per_merchant"].iloc[::-1]
    ax2.barh([short(n) for n in top.index], top.values, color=cm.YlOrRd(norm(top.values)), edgecolor="#1f2937", linewidth=0.3)
    for i, v in enumerate(top.values):
        ax2.text(v + 1, i, f"{v:.0f}", va="center", fontsize=10)
    ax2.set_xlim(0, top.max() * 1.15)
    ax2.set_title("10 states with the most users per merchant")
    ax2.grid(axis="y", visible=False)
    fig.text(0.02, 0.02, "Small territories are hard to see on the map; use the bars.", fontsize=8.5, color=C_GREY)
    save(fig, "12_choropleth_users_per_merchant.png")


# ------------------------------------------------------------------ 13 guide check summary
def fig_checks():
    c = C.build_checks(t, F)
    ct = pd.crosstab(c.section, c.status).reindex(columns=["match", "close", "differs"], fill_value=0)
    ct["n"] = ct.sum(axis=1)
    ct = ct.sort_values("n")
    fig, ax = plt.subplots(figsize=(11, 5.6))
    left = np.zeros(len(ct))
    for col, color in [("match", C_POS), ("close", "#f2c14e"), ("differs", C_ACCENT)]:
        ax.barh(ct.index, ct[col], left=left, color=color, label=col)
        for i, (l, v) in enumerate(zip(left, ct[col])):
            if v:
                ax.text(l + v / 2, i, str(v), ha="center", va="center", color="white" if col != "close" else C_INK, fontweight="bold")
        left += ct[col].values
    ax.legend(ncol=3, loc="lower right", frameon=False)
    ax.set_xlabel("number of claims in the guide")
    ax.grid(axis="y", visible=False)
    tot = c.status.value_counts()
    ax.set_title(f"The guide's {len(c)} numeric claims: {tot.get('match', 0)} match, {tot.get('close', 0)} close, {tot.get('differs', 0)} differ", pad=10)
    save(fig, "13_guide_checks.png", source=False)


# ------------------------------------------------------------------ 01 hero
def fig_hero():
    s25 = F["state25"].copy()
    s25["lc"] = s25.amount / P.LAKH_CRORE
    fig = plt.figure(figsize=(17, 10.2))
    gs = GridSpec(3, 3, height_ratios=[0.6, 2.0, 2.0], width_ratios=[1.2, 1, 1], hspace=0.45, wspace=0.28, left=0.03, right=0.985, top=0.86, bottom=0.07)
    cg_v = P.cagr(y.value_lc[2018], y.value_lc[2025], 7) * 100
    cg_c = P.cagr(y.count_bn[2018], y.count_bn[2025], 7) * 100
    kpis = [(f"Rs {y.value_lc[2025]:.1f} lakh crore", f"2025 transaction value ({cg_v:.0f}% a year since 2018)"),
            (f"{y.count_bn[2025]:.1f} bn", f"2025 transactions ({cg_c:.0f}% a year since 2018)"),
            (f"Rs {y.atv[2025]:,.0f}", f"average ticket 2025 (peak Rs {y.atv.max():,.0f} in {int(y.atv.idxmax())})"),
            (f"{mix.loc[2025, 'Retail']:.0f}%", f"merchant share of 2025 transactions ({mix.loc[2018, 'Retail']:.0f}% in 2018)")]
    inner = gs[0, :].subgridspec(1, 4, wspace=0.06)
    for i, (big, small) in enumerate(kpis):
        ax = fig.add_subplot(inner[i])
        ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, facecolor="#f3f4f6", edgecolor="none"))
        ax.text(0.5, 0.64, big, ha="center", va="center", fontsize=22, fontweight="bold", color=C_NE, transform=ax.transAxes)
        ax.text(0.5, 0.2, small, ha="center", va="center", fontsize=10, transform=ax.transAxes)
    axm = fig.add_subplot(gs[1:, 0])
    norm = PowerNorm(0.5, vmin=0, vmax=s25.lc.max())
    pc = draw_map(axm, {P.geo_name(a): b for a, b in zip(s25.state, s25.lc)}, "YlGnBu", norm)
    cb = fig.colorbar(pc, ax=axm, orientation="horizontal", fraction=0.045, pad=0.0, shrink=0.8, ticks=[0, 1, 5, 10, 15])
    cb.set_label("2025 transaction value (Rs lakh crore)")
    axm.set_title("Value by state, 2025")
    ax = fig.add_subplot(gs[1, 1:])
    ax.semilogy(q.x, q.value_lc, color=C_P2P, lw=2.8)
    covid_span(ax)
    ax.yaxis.set_major_formatter(plain)
    ax.set_title("Quarterly value, Rs lakh crore (log scale)")
    ax.text(2020.35, 0.18, "COVID-19\nlockdown", fontsize=9, color=C_GREY, ha="center")
    ax.annotate(f"{q.value_lc.iloc[-1]:.1f}", xy=(q.x.iloc[-1], q.value_lc.iloc[-1]), xytext=(2025.2, 12), fontsize=10, arrowprops=dict(arrowstyle="->", color=C_GREY))
    ax = fig.add_subplot(gs[2, 1])
    yrs = mix.index.to_numpy()
    ax.stackplot(yrs, mix["P2P"], mix["Retail"], mix["Utility"], colors=[C_P2P, C_RETAIL, C_UTIL], alpha=0.95)
    ax.text(2019.6, 22, "P2P", color="white", fontweight="bold")
    ax.text(2021.9, 70, "Retail", color="white", fontweight="bold")
    ax.set_xlim(2018, 2026)
    ax.set_ylim(0, 100)
    ax.set_title("Share of transactions by type, %")
    ax.set_xticks([2018, 2020, 2022, 2024, 2026])
    ax.set_xticklabels(["2018", "2020", "2022", "2024", "2026 H1"])
    ax.grid(False)
    ax = fig.add_subplot(gs[2, 2])
    top = s25.head(8).iloc[::-1]
    ax.barh(top.state, top.share_pct, color=C_RETAIL)
    for i, v in enumerate(top.share_pct):
        ax.text(v + 0.15, i, f"{v:.1f}%", va="center", fontsize=9.5)
    ax.set_xlim(0, top.share_pct.max() * 1.25)
    ax.set_title("Share of India's 2025 value")
    ax.tick_params(axis="y", labelsize=9.5)
    ax.grid(axis="y", visible=False)
    fig.suptitle("PhonePe Pulse: how India's digital payments grew 2018 - 2026 H1", x=0.03, ha="left", fontsize=21, fontweight="bold", y=0.965)
    fig.text(0.03, 0.915, "36 states and union territories, 783 districts, 34 quarters. Every number on this page is computed from the data files in this repository.",
             fontsize=11.5, color=C_GREY)
    save(fig, "01_dashboard_overview.png")


if __name__ == "__main__":
    for fn in (fig_growth, fig_mix, fig_map_value, fig_top, fig_treemap, fig_yoy, fig_atv, fig_users, fig_covid, fig_season, fig_map_upm,
               fig_checks, fig_hero):
        fn()
    (P.ROOT / "results" / "extra_numbers.json").write_text(json.dumps(EXTRA, indent=2))
    print("done")
