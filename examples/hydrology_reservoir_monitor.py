"""Combine ENA and EARM history in one hydro conditions monitor."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from _common import (
    excel_safe_frame,
    parse_dates,
    positive_int,
    prepare_output_dir,
    require_columns,
    require_rows,
)

from index_energia import DailyMonthlyPeriod, EnaVariant, IndexEnergia, Submarket


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Combine daily ENA (% MLT) and stored energy history by submarket."
    )
    parser.add_argument("--days", type=positive_int, default=180)
    parser.add_argument(
        "--submarket", type=Submarket, choices=list(Submarket), default=Submarket.SE
    )
    parser.add_argument("--output-dir", type=Path, default=None)
    return parser


def build_monitor(ena: pd.DataFrame, reservoirs: pd.DataFrame) -> pd.DataFrame:
    require_columns(ena, {"date", "ena_percentualmlt", "ena_mwmed"}, "ENA")
    require_columns(reservoirs, {"date", "value"}, "reservoir history")
    ena = parse_dates(ena)
    reservoirs = parse_dates(reservoirs).rename(columns={"value": "earm_pct"})
    monitor = ena.merge(
        reservoirs[["date", "earm_pct"]],
        on="date",
        how="inner",
        validate="one_to_one",
    ).sort_values("date")
    require_rows(monitor, "ENA and EARM intersection")
    monitor["ena_pct_mlt_7d_avg"] = (
        monitor["ena_percentualmlt"].rolling(7, min_periods=1).mean()
    )
    monitor["earm_7d_change_pp"] = monitor["earm_pct"].diff(7)
    return monitor


def run(days: int, submarket: Submarket, output_dir: Path | None) -> None:
    with IndexEnergia() as sdk:
        ena_response = sdk.ons.hydrology.ena_submarket(
            submarket=submarket,
            days=days,
            variant=EnaVariant.STORABLE,
        )
        reservoirs_response = sdk.ons.reservoirs.history_full(
            submarket=submarket,
            frequency=DailyMonthlyPeriod.DAILY,
            limit=days,
        )

    ena = ena_response.to_dataframe(path="values")
    reservoirs = reservoirs_response.to_dataframe(path="reservoirs_data")
    monitor = build_monitor(ena, reservoirs)
    destination = prepare_output_dir(output_dir)

    workbook = destination / f"hydro_monitor_{submarket.value}.xlsx"
    with pd.ExcelWriter(workbook, engine="openpyxl") as writer:
        excel_safe_frame(monitor).to_excel(writer, sheet_name="ENA x EARM", index=False)
        excel_safe_frame(ena).to_excel(writer, sheet_name="ENA raw", index=False)
        excel_safe_frame(reservoirs).to_excel(writer, sheet_name="EARM raw", index=False)

    figure, axis = plt.subplots(figsize=(11, 6))
    axis.plot(monitor["date"], monitor["ena_percentualmlt"], label="ENA % MLT", alpha=0.4)
    axis.plot(monitor["date"], monitor["ena_pct_mlt_7d_avg"], label="ENA 7-day avg")
    axis.plot(monitor["date"], monitor["earm_pct"], label="EARM %")
    axis.axhline(100, color="black", linestyle="--", linewidth=0.8, label="100% MLT")
    axis.set(title=f"Hydro conditions | {submarket.value}", ylabel="Percent")
    axis.legend()
    axis.grid(alpha=0.2)
    figure.autofmt_xdate()
    figure.tight_layout()
    chart = destination / f"hydro_monitor_{submarket.value}.png"
    figure.savefig(chart, dpi=160)
    plt.close(figure)

    latest = monitor.iloc[-1]
    print(f"Latest ENA: {latest['ena_percentualmlt']:.2f}% MLT")
    print(f"Latest EARM: {latest['earm_pct']:.2f}%")
    print(f"7-day EARM change: {latest['earm_7d_change_pp']:.2f} p.p.")
    print(f"Workbook: {workbook}")
    print(f"Chart: {chart}")


def main() -> None:
    args = build_parser().parse_args()
    run(days=args.days, submarket=args.submarket, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
