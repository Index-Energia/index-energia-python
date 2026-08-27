from __future__ import annotations

from pathlib import Path

import pandas as pd
from _common import excel_safe_frame, parse_dates
from daily_market_report import build_kpis
from hydrology_reservoir_monitor import build_monitor
from load_price_correlation import build_analysis
from pld_cmo_spread import build_spread

from index_energia import Submarket, SubmarketWithSin


def test_excel_safe_frame_removes_timezone_without_mutating_source(tmp_path: Path) -> None:
    source = parse_dates(pd.DataFrame([{"date": "2026-08-23T03:00:00-03:00"}]))
    export = excel_safe_frame(source)
    output = tmp_path / "timezone-safe.xlsx"

    export.to_excel(output, index=False)

    assert source["date"].dt.tz is not None
    assert export["date"].dt.tz is None
    assert output.exists()


def test_build_spread_calculates_market_metrics() -> None:
    pld = pd.DataFrame(
        [
            {"date": "2026-08-01", "submarket": "SUDESTE", "price": 120.0},
            {"date": "2026-08-02", "submarket": "SUDESTE", "price": 150.0},
        ]
    )
    cmo = pd.DataFrame(
        [
            {"date": "2026-08-01", "submarket": "SUDESTE", "price": 100.0},
            {"date": "2026-08-02", "submarket": "SUDESTE", "price": 110.0},
        ]
    )

    spread = build_spread(pld, cmo)

    assert spread["spread_brl_mwh"].tolist() == [20.0, 40.0]
    assert spread["spread_7d_avg"].tolist() == [20.0, 30.0]


def test_build_load_analysis_filters_submarket_and_joins_dates() -> None:
    pld = pd.DataFrame(
        [
            {
                "date": "2026-08-01",
                "submarket": "SUDESTE",
                "average_price": 120.0,
            },
            {"date": "2026-08-01", "submarket": "SUL", "average_price": 80.0},
        ]
    )
    load = pd.DataFrame(
        [
            {
                "date": "2026-08-01",
                "submarket": "SUDESTE",
                "avg_load": 45000.0,
                "is_projected": False,
            }
        ]
    )

    analysis = build_analysis(pld, load, SubmarketWithSin.SE)

    assert len(analysis) == 1
    assert analysis.iloc[0]["load_mwmed"] == 45000.0
    assert analysis.iloc[0]["pld_brl_mwh"] == 120.0


def test_build_hydro_monitor_combines_ena_and_earm() -> None:
    ena = pd.DataFrame(
        [
            {"date": "2026-08-01", "ena_percentualmlt": 85.0, "ena_mwmed": 18000.0},
            {"date": "2026-08-02", "ena_percentualmlt": 95.0, "ena_mwmed": 19000.0},
        ]
    )
    reservoirs = pd.DataFrame(
        [
            {"date": "2026-08-01", "value": 62.0},
            {"date": "2026-08-02", "value": 63.0},
        ]
    )

    monitor = build_monitor(ena, reservoirs)

    assert monitor["earm_pct"].tolist() == [62.0, 63.0]
    assert monitor["ena_pct_mlt_7d_avg"].tolist() == [85.0, 90.0]


def test_daily_report_kpis_cross_three_datasets() -> None:
    pld = pd.DataFrame(
        [{"date": "2026-08-01", "submarket": "SUDESTE", "price": 125.0}]
    )
    cmo = pd.DataFrame(
        [{"date": "2026-08-01", "submarket": "SUDESTE", "price": 100.0}]
    )
    load = pd.DataFrame(
        [{"day": "2026-08-01", "submarket": "SUDESTE", "average": 47000.0}]
    )

    kpis = build_kpis(pld, cmo, load, Submarket.SE)
    metrics = dict(zip(kpis["metric"], kpis["value"], strict=True))

    assert metrics["PLD-CMO spread"] == 25.0
    assert metrics["Average load"] == 47000.0