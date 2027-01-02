#!/bin/bash
# Rebuild every output from the raw checkpoints: CSVs, hypothesis tests, dashboard.
set -e
cd "$(dirname "$0")"
python3 build_master.py 50 >/dev/null
python3 extra_analysis.py >/dev/null
python3 stats_more.py >/dev/null
python3 ip_market.py >/dev/null
python3 hypothesis.py | grep -v "^1-50\|^51-200\|^201"
python3 build_dashboard.py
python3 build_mobile_report.py >/dev/null
