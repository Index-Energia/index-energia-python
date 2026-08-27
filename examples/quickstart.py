"""Fetch typed PLD and CMO data without requiring pandas."""

from __future__ import annotations

import argparse

from index_energia import (
    DailyHourlyPeriod,
    DailyMonthlyHourlyPeriod,
    IndexEnergia,
    Submarket,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compare the latest daily PLD and CMO observations."
    )
    parser.add_argument("--days", type=int, default=7, help="Number of days to request.")
    parser.add_argument(
        "--submarket",
        type=Submarket,
        choices=list(Submarket),
        default=Submarket.SE,
        help="ONS/CCEE submarket code.",
    )
    return parser


def run(days: int, submarket: Submarket) -> None:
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

    pld_rows = pld_response.data.data if pld_response.data else []
    cmo_rows = cmo_response.data.data if cmo_response.data else []

    print(f"Submarket: {submarket.value}")
    print(f"PLD observations: {len(pld_rows)}")
    print(f"CMO observations: {len(cmo_rows)}")

    if pld_rows:
        latest_pld = pld_rows[-1]
        print(f"Latest PLD: {latest_pld.date} | {latest_pld.price:.2f} BRL/MWh")
    if cmo_rows:
        latest_cmo = cmo_rows[-1]
        price = "n/a" if latest_cmo.price is None else f"{latest_cmo.price:.2f} BRL/MWh"
        print(f"Latest CMO: {latest_cmo.date} | {price}")


def main() -> None:
    args = build_parser().parse_args()
    run(days=args.days, submarket=args.submarket)


if __name__ == "__main__":
    main()
