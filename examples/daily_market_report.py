"""Create a multi-source daily market workbook with four API requests."""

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
    DailyHourlyPeriod,
    DailyMonthlyHourlyPeriod,
    IndexEnergia,
    Submarket,
    SubmarketWithSin,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create an Excel market pack with PLD, CMO, load and generation mix."
    )
    parser.add_argument("--days", type=positive_int, default=30)
    parser.add_argument(
        "--submarket", type=Submarket, choices=list(Submarket), default=Submarket.SE
    )
    parser.add_argument("--output-dir", type=Path, default=None)
    return parser


def build_kpis(
    pld: pd.DataFrame,
    cmo: pd.DataFrame,
    load: pd.DataFrame,
    submarket: Submarket,
) -> pd.DataFrame:
    require_columns(pld, {"date", "submarket", "price"}, "PLD")
    require_columns(cmo, {"date", "submarket", "price"}, "CMO")
    require_columns(load, {"day", "submarket", "average"}, "load")
    normalized = normalized_submarket(submarket.value)

    pld = parse_dates(pld).loc[lambda frame: frame["submarket"] == normalized]
    cmo = parse_dates(cmo).loc[lambda frame: frame["submarket"] == normalized]
    load = load.rename(columns={"day": "date", "average": "load_mwmed"})
    load = parse_dates(load).loc[lambda frame: frame["submarket"] == normalized]
    require_rows(pld, "PLD")
    require_rows(cmo, "CMO")
    require_rows(load, "load")

    latest_pld = pld.sort_values("date").iloc[-1]
    latest_cmo = cmo.dropna(subset=["price"]).sort_values("date").iloc[-1]
    latest_load = load.sort_values("date").iloc[-1]
    return pd.DataFrame(
        [
            {"metric": "PLD", "value": latest_pld["price"], "unit": "BRL/MWh"},
            {"metric": "CMO", "value": latest_cmo["price"], "unit": "BRL/MWh"},
            {
                "metric": "PLD-CMO spread",
                "value": latest_pld["price"] - latest_cmo["price"],
                "unit": "BRL/MWh",
            },
            {"metric": "Average load", "value": latest_load["load_mwmed"], "unit": "MW"},
        ]
    )


def run(days: int, submarket: Submarket, output_dir: Path | None) -> None:
    load_submarket = SubmarketWithSin(submarket.value)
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
        load_response = sdk.ons.load.average_last_days(
            days=days,
            submarket=load_submarket,
        )
        generation_response = sdk.ons.generation.consolidated_by_source(
            submarket=load_submarket,
            period=DailyHourlyPeriod.DAILY,
            limit=days,
        )

    pld = pld_response.to_dataframe()
    cmo = cmo_response.to_dataframe()
    load = load_response.to_dataframe()
    generation = generation_response.to_dataframe()
    require_columns(generation, {"date", "power_source", "value"}, "generation")
    generation = parse_dates(generation)
    require_rows(generation, "generation")
    kpis = build_kpis(pld, cmo, load, submarket)
    destination = prepare_output_dir(output_dir)

    workbook = destination / f"daily_market_report_{submarket.value}.xlsx"
    with pd.ExcelWriter(workbook, engine="openpyxl") as writer:
        excel_safe_frame(kpis).to_excel(writer, sheet_name="Executive summary", index=False)
        excel_safe_frame(pld).to_excel(writer, sheet_name="PLD", index=False)
        excel_safe_frame(cmo).to_excel(writer, sheet_name="CMO", index=False)
        excel_safe_frame(load).to_excel(writer, sheet_name="Load", index=False)
        excel_safe_frame(generation).to_excel(writer, sheet_name="Generation", index=False)

    latest_date = generation["date"].max()
    latest_mix = generation.loc[generation["date"] == latest_date].dropna(subset=["value"])
    latest_mix = latest_mix.loc[latest_mix["power_source"] != "total"]
    figure, axis = plt.subplots(figsize=(9, 5))
    axis.bar(latest_mix["power_source"], latest_mix["value"])
    axis.set(title=f"Latest reported generation mix | {submarket.value}", ylabel="API value")
    axis.grid(axis="y", alpha=0.2)
    figure.tight_layout()
    chart = destination / f"daily_market_report_{submarket.value}.png"
    figure.savefig(chart, dpi=160)
    plt.close(figure)

    print(kpis.to_string(index=False))
    print(f"Workbook: {workbook}")
    print(f"Chart: {chart}")


def main() -> None:
    args = build_parser().parse_args()
    run(days=args.days, submarket=args.submarket, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
