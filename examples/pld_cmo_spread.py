"""Build a daily PLD-CMO spread monitor with Excel and PNG outputs."""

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

from index_energia import (
    DailyHourlyPeriod,
    DailyMonthlyHourlyPeriod,
    IndexEnergia,
    Submarket,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calculate daily PLD-CMO spread and export an analyst-ready workbook."
    )
    parser.add_argument("--days", type=positive_int, default=90)
    parser.add_argument(
        "--submarket", type=Submarket, choices=list(Submarket), default=Submarket.SE
    )
    parser.add_argument("--output-dir", type=Path, default=None)
    return parser


def build_spread(pld: pd.DataFrame, cmo: pd.DataFrame) -> pd.DataFrame:
    require_columns(pld, {"date", "submarket", "price"}, "PLD")
    require_columns(cmo, {"date", "submarket", "price"}, "CMO")

    pld = parse_dates(pld).rename(columns={"price": "pld_brl_mwh"})
    cmo = parse_dates(cmo).rename(columns={"price": "cmo_brl_mwh"})
    spread = pld.merge(
        cmo[["date", "submarket", "cmo_brl_mwh"]],
        on=["date", "submarket"],
        how="inner",
        validate="one_to_one",
    ).sort_values("date")
    spread = spread.dropna(subset=["pld_brl_mwh", "cmo_brl_mwh"])
    require_rows(spread, "PLD-CMO intersection")

    spread["spread_brl_mwh"] = spread["pld_brl_mwh"] - spread["cmo_brl_mwh"]
    nonzero_cmo = spread["cmo_brl_mwh"].replace(0, pd.NA)
    spread["spread_pct_of_cmo"] = spread["spread_brl_mwh"] / nonzero_cmo * 100
    spread["spread_7d_avg"] = spread["spread_brl_mwh"].rolling(7, min_periods=1).mean()
    return spread


def run(days: int, submarket: Submarket, output_dir: Path | None) -> None:
    with IndexEnergia() as sdk:
        pld_response = sdk.ccee.pld.prices(
            limit=days,
            period=DailyMonthlyHourlyPeriod.DAILY,
            submarket=submarket,
        )
        cmo_response = sdk.ons.cmo.prices(
            days=days,
            frequency=DailyHourlyPeriod.DAILY,
            submarket=submarket,
        )

    pld = pld_response.to_dataframe()
    cmo = cmo_response.to_dataframe()
    spread = build_spread(pld, cmo)
    destination = prepare_output_dir(output_dir)

    workbook = destination / f"pld_cmo_spread_{submarket.value}.xlsx"
    with pd.ExcelWriter(workbook, engine="openpyxl") as writer:
        excel_safe_frame(pld).to_excel(writer, sheet_name="PLD", index=False)
        excel_safe_frame(cmo).to_excel(writer, sheet_name="CMO", index=False)
        excel_safe_frame(spread).to_excel(writer, sheet_name="Spread", index=False)

    figure, axis = plt.subplots(figsize=(11, 6))
    axis.plot(spread["date"], spread["spread_brl_mwh"], label="Daily spread", alpha=0.55)
    axis.plot(spread["date"], spread["spread_7d_avg"], label="7-day average", linewidth=2)
    axis.axhline(0, color="black", linewidth=0.8)
    axis.set(title=f"PLD - CMO spread | {submarket.value}", ylabel="BRL/MWh")
    axis.legend()
    axis.grid(alpha=0.2)
    figure.autofmt_xdate()
    figure.tight_layout()
    chart = destination / f"pld_cmo_spread_{submarket.value}.png"
    figure.savefig(chart, dpi=160)
    plt.close(figure)

    correlation = spread["pld_brl_mwh"].corr(spread["cmo_brl_mwh"])
    print(f"Rows analyzed: {len(spread)}")
    print(f"Average spread: {spread['spread_brl_mwh'].mean():.2f} BRL/MWh")
    print(f"PLD-CMO correlation: {correlation:.3f}")
    print(f"Workbook: {workbook}")
    print(f"Chart: {chart}")


def main() -> None:
    args = build_parser().parse_args()
    run(days=args.days, submarket=args.submarket, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
