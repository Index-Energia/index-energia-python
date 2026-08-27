"""Cross daily load and PLD to inspect price sensitivity by submarket."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from _common import (
    excel_safe_frame,
    normalized_submarket,
    parse_dates,
    positive_int,
    prepare_output_dir,
    require_columns,
    require_rows,
)

from index_energia import (
    DailyMonthlyPeriod,
    DailyMonthlyYearlyPeriod,
    IndexEnergia,
    SubmarketWithSin,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Join average load and PLD, calculate correlation and highlight projections."
    )
    parser.add_argument("--days", type=positive_int, default=180)
    parser.add_argument(
        "--submarket",
        type=SubmarketWithSin,
        choices=list(SubmarketWithSin),
        default=SubmarketWithSin.SE,
    )
    parser.add_argument("--output-dir", type=Path, default=None)
    return parser


def build_analysis(
    pld: pd.DataFrame,
    load: pd.DataFrame,
    submarket: SubmarketWithSin,
) -> pd.DataFrame:
    require_columns(pld, {"date", "submarket", "average_price"}, "PLD average")
    require_columns(load, {"date", "submarket", "avg_load", "is_projected"}, "load")

    normalized = normalized_submarket(submarket.value)
    pld = pld.loc[pld["submarket"] == normalized].copy()
    load = load.loc[load["submarket"] == normalized].copy()
    pld = parse_dates(pld).rename(columns={"average_price": "pld_brl_mwh"})
    load = parse_dates(load).rename(columns={"avg_load": "load_mwmed"})
    analysis = load.merge(
        pld[["date", "pld_brl_mwh"]],
        on="date",
        how="inner",
        validate="one_to_one",
    ).sort_values("date")
    analysis = analysis.dropna(subset=["load_mwmed", "pld_brl_mwh"])
    require_rows(analysis, "load and PLD intersection")
    analysis["load_7d_avg"] = analysis["load_mwmed"].rolling(7, min_periods=1).mean()
    return analysis


def run(days: int, submarket: SubmarketWithSin, output_dir: Path | None) -> None:
    with IndexEnergia() as sdk:
        pld_response = sdk.ccee.pld.average(
            limit=days,
            period=DailyMonthlyYearlyPeriod.DAILY,
        )
        load_response = sdk.ons.load.average_by_submarket_by_period(
            submarket=submarket,
            period=DailyMonthlyPeriod.DAILY,
            limit=days,
        )

    pld = pld_response.to_dataframe()
    load = load_response.to_dataframe()
    analysis = build_analysis(pld, load, submarket)
    destination = prepare_output_dir(output_dir)

    workbook = destination / f"load_pld_correlation_{submarket.value}.xlsx"
    with pd.ExcelWriter(workbook, engine="openpyxl") as writer:
        excel_safe_frame(analysis).to_excel(writer, sheet_name="Load x PLD", index=False)
        excel_safe_frame(pld).to_excel(writer, sheet_name="PLD raw", index=False)
        excel_safe_frame(load).to_excel(writer, sheet_name="Load raw", index=False)

    observed = analysis.loc[~analysis["is_projected"].astype(bool)]
    projected = analysis.loc[analysis["is_projected"].astype(bool)]
    figure, (timeline_axis, scatter_axis) = plt.subplots(1, 2, figsize=(14, 5))
    timeline_axis.plot(analysis["date"], analysis["load_mwmed"], label="Load")
    timeline_axis.plot(analysis["date"], analysis["load_7d_avg"], label="7-day average")
    timeline_axis.set(title="Load history", ylabel="Average MW")
    timeline_axis.legend()
    timeline_axis.grid(alpha=0.2)

    scatter_axis.scatter(observed["load_mwmed"], observed["pld_brl_mwh"], label="Observed")
    if not projected.empty:
        scatter_axis.scatter(
            projected["load_mwmed"],
            projected["pld_brl_mwh"],
            marker="x",
            label="Projected load",
        )
    scatter_axis.set(xlabel="Average MW", ylabel="PLD (BRL/MWh)", title="Load x PLD")
    scatter_axis.legend()
    scatter_axis.grid(alpha=0.2)
    figure.tight_layout()
    chart = destination / f"load_pld_correlation_{submarket.value}.png"
    figure.savefig(chart, dpi=160)
    plt.close(figure)

    correlation = observed["load_mwmed"].corr(observed["pld_brl_mwh"])
    print(f"Observed rows: {len(observed)}")
    print(f"Load-PLD correlation: {correlation:.3f}")
    print(f"Workbook: {workbook}")
    print(f"Chart: {chart}")


def main() -> None:
    args = build_parser().parse_args()
    run(days=args.days, submarket=args.submarket, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
