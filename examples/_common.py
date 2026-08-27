from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "output"
NORMALIZED_SUBMARKETS = {
    "SE": "SUDESTE",
    "SU": "SUL",
    "NE": "NORDESTE",
    "NO": "NORTE",
    "SIN": "SIN",
}


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise ValueError("value must be greater than zero")
    return parsed


def normalized_submarket(code: str) -> str:
    try:
        return NORMALIZED_SUBMARKETS[code]
    except KeyError as exc:
        raise ValueError(f"Unknown submarket code: {code}") from exc


def prepare_output_dir(path: Path | None) -> Path:
    output_dir = path or DEFAULT_OUTPUT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def require_columns(frame: pd.DataFrame, columns: set[str], dataset: str) -> None:
    missing = columns.difference(frame.columns)
    if missing:
        missing_names = ", ".join(sorted(missing))
        raise ValueError(f"{dataset} did not return required columns: {missing_names}")


def parse_dates(frame: pd.DataFrame, column: str = "date") -> pd.DataFrame:
    parsed = frame.copy()
    parsed[column] = pd.to_datetime(parsed[column], errors="raise", utc=True)
    return parsed


def excel_safe_frame(frame: pd.DataFrame) -> pd.DataFrame:
    export = frame.copy()
    for column in export.columns:
        series = export[column]
        if isinstance(series.dtype, pd.DatetimeTZDtype):
            export[column] = series.dt.tz_localize(None)
        elif series.dtype == "object":
            export[column] = series.map(_without_timezone)
    return export


def _without_timezone(value: object) -> object:
    if isinstance(value, pd.Timestamp) and value.tzinfo is not None:
        return value.tz_localize(None)
    if isinstance(value, datetime) and value.tzinfo is not None:
        return value.replace(tzinfo=None)
    return value


def require_rows(frame: pd.DataFrame, dataset: str) -> None:
    if frame.empty:
        raise ValueError(f"{dataset} returned no rows for the selected filters")
