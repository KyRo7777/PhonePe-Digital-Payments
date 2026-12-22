"""The Streamlit app runs headless for every metric and shows the live numbers; the standalone plotly dashboard has a frame per quarter."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import phonepe as P  # noqa: E402


def test_streamlit_app_runs_and_shows_live_kpis():
    stt = pytest.importorskip("streamlit.testing.v1")
    at = stt.AppTest.from_file(str(ROOT / "app.py"), default_timeout=180).run()
    assert not at.exception
    t = P.load_all()
    m = t["map_transaction"].query("year == 2025 and quarter == 4")
    assert at.metric[0].value == f"{m.amount.sum() / P.LAKH_CRORE:,.2f}"
    for label in list(at.sidebar.selectbox[2].options):
        at.sidebar.selectbox[2].select(label).run()
        assert not at.exception, label
    at.sidebar.selectbox[3].select("Karnataka").run()
    assert not at.exception


def test_plotly_dashboard_has_one_frame_per_quarter():
    html = ROOT / "dashboard" / "phonepe_value_by_quarter.html"
    if not html.exists():
        pytest.skip("run scripts/make_dashboard_html.py first")
    text = html.read_text()
    q = P.national_quarterly(P.load_all())
    assert len(q) == 34
    for p in q["period"].astype(str):
        assert f'"name":"{p}"' in text, p
