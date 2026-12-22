#!/usr/bin/env bash
# Rebuild everything from the public PhonePe Pulse repo and re-run every check. About 3 minutes.
# Needs python3 with: pip install -r requirements.txt
set -euo pipefail
cd "$(dirname "$0")"
bash scripts/build_data.sh
(cd data && sha256sum -c SHA256SUMS)
python3 scripts/run_sql.py
python3 checks.py
python3 scripts/independent_check.py
python3 scripts/make_figures.py
python3 scripts/make_dashboard_html.py
python3 scripts/build_notebook.py
python3 scripts/build_readme.py
python3 -m pytest -q tests
echo "ALL DONE"
