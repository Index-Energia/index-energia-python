from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_SCRIPTS = [
    "quickstart.py",
    "pld_cmo_spread.py",
    "load_price_correlation.py",
    "hydrology_reservoir_monitor.py",
    "daily_market_report.py",
]


def test_example_help_does_not_require_api_key_or_network() -> None:
    for script in EXAMPLE_SCRIPTS:
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "examples" / script), "--help"],
            cwd=PROJECT_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0, f"{script}: {result.stderr}"
        assert "--help" in result.stdout