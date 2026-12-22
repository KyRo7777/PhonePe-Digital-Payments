"""Tests for the PhonePe analysis: data validation (guide 5A), statistics (guide 5B), guide claims, SQL vs pandas, stdlib check."""
import hashlib
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import checks as C  # noqa: E402
import phonepe as P  # noqa: E402
from run_sql import run_all  # noqa: E402

T = P.load_all()
F = C.facts(T)
VAL = C.validation(T)
EXPECTED_DIFFER = {"Y9", "U4", "U5", "U6", "U9"}
EXPECTED_CLOSE = {"Y3", "U8", "C3"}


@pytest.fixture(scope="session")
def checks():
    return C.build_checks(T, F).set_index("id")


@pytest.fixture(scope="session")
def sql():
    return run_all(ROOT / "results" / "sql")


# ---------------------------------------------------------------- A. data validation (guide section 5A)
@pytest.mark.parametrize("name", list(VAL))
def test_validation(name):
    guide, live, ok = VAL[name]
    assert ok, f"{name}: guide {guide}, live {live}"


def test_csv_files_are_byte_identical_to_the_guide_copy():
    for line in (ROOT / "data" / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((ROOT / "data" / name).read_bytes()).hexdigest() == digest, name


def test_data_profile_matches_files():
    pc = C.profile_checks(T)
    assert len(pc) > 100
    assert (pc.status == "match").all(), pc[pc.status != "match"]


def test_geojson_has_36_features_and_every_state_maps():
    assert len(P.geo_state_names()) == 36
    assert {P.geo_name(s) for s in T["map_transaction"].state.unique()} == P.geo_state_names()


def test_state_and_district_name_cleaning():
    assert P.clean_state(pd.Series(["andaman-&-nicobar-islands"])).iloc[0] == "Andaman & Nicobar Islands"
    assert P.clean_district(pd.Series(["bengaluru urban district"])).iloc[0] == "Bengaluru Urban"


# ---------------------------------------------------------------- B. statistics (guide section 5B)
def test_north_east_grows_faster(checks):
    assert checks.loc["N1", "live"] == 8
    assert float(checks.loc["N5", "live"]) < 1e-4
    assert checks.loc["N5", "status"] == "match"


def test_seasonality_raw_is_significant_but_detrended_is_not():
    qs = F["qshare"]
    assert stats.f_oneway(*[qs[c] for c in qs]).pvalue < 1e-4
    si = F["sidx"]
    si = si[(si.index.year >= 2021) & (si.index.year <= 2025)]
    p = stats.f_oneway(*[si[si.quarter == k]["ratio"] for k in (1, 2, 3, 4)]).pvalue
    assert p > 0.05, "after removing the trend there should be no significant quarter effect"


def test_atv_vs_users_per_merchant_not_significant(checks):
    assert checks.loc["R1", "status"] == "match" and checks.loc["R2", "status"] == "match"
    assert float(checks.loc["R2", "live"]) > 0.05


def test_loglinear_growth_recovers_a_known_rate():
    q = pd.DataFrame({"amount": 100 * 1.5 ** (np.arange(24) / 4)})
    g, r2, _, _ = P.loglinear_growth(q)
    assert g == pytest.approx(0.5, rel=1e-9) and r2 == pytest.approx(1.0)


def test_cagr():
    assert P.cagr(100, 200, 1) == pytest.approx(1.0)
    assert P.cagr(1, 1024, 10) == pytest.approx(1.0)


# ---------------------------------------------------------------- the guide's own numbers
def test_guide_claims_are_what_we_documented(checks):
    differ = set(checks.index[checks.status == "differs"])
    close = set(checks.index[checks.status == "close"])
    assert differ == EXPECTED_DIFFER
    assert close == EXPECTED_CLOSE
    assert (checks.loc[sorted(differ | close), "note"].str.len() > 0).all(), "every deviation needs an explanation"


def test_guide_per_state_merchant_figures_are_the_q4_2025_ones(checks):
    for cid in ("U4b", "U5b", "U6b", "U7b", "U8b", "U9b"):
        assert checks.loc[cid, "status"] == "match", cid


def test_headline_growth_matches(checks):
    for cid in ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "G9", "G10"):
        assert checks.loc[cid, "status"] == "match", cid


# ---------------------------------------------------------------- SQL vs pandas
def test_sql_growth(sql):
    s, y = sql["01_growth"].set_index("year"), F["y"]
    assert np.allclose(s.value_lakh_crore, y.value_lc) and (s.txn_count == y["count"]).all() and np.allclose(s.atv, y.atv)


def test_sql_mix(sql):
    s = sql["02_mix"].pivot(index="year", columns="transaction_type", values="share_pct")
    assert np.allclose(s, F["mix"][s.columns])


def test_sql_states(sql):
    s = sql["03_states"]
    s["state"] = P.clean_state(s["state"])
    s25 = F["state25"].set_index("state")
    assert np.allclose(s.set_index("state").share_2025_pct.sort_index(), s25.share_pct.sort_index())
    assert np.allclose(s.set_index("state").yoy_2025_pct.sort_index(), F["yoy"].sort_index())


def test_sql_districts(sql):
    s, d = sql["04_districts"], F["d25"].head(10)
    assert np.allclose(s.amount.values, d.amount.values)
    assert s.n_districts.iloc[0] == len(F["d25"]) == 783
    assert s.cumulative_share_pct.iloc[-1] == pytest.approx(P.top_n_share(F["d25"], 10))


def test_sql_users_merchants(sql):
    s = sql["05_users_merchants"]
    s["state"] = P.clean_state(s["state"])
    assert np.allclose(s.set_index("state").users_per_merchant.sort_index(), F["upm_26q2"].users_per_merchant.sort_index())


def test_sql_seasonality(sql):
    s = sql["06_seasonality"].pivot(index="year", columns="quarter", values="share_pct")
    assert np.allclose(s, F["qshare"])


def test_sql_district_sums_equal_state_totals(sql):
    v = sql["07_validation"].iloc[0]
    assert v.state_quarters == v.exact_matches == 1224 and v.missing_in_district_table == 0


# ---------------------------------------------------------------- independent re-computation
def test_independent_stdlib_recomputation_agrees():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "independent_check.py")], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "41 of 41" in r.stdout
