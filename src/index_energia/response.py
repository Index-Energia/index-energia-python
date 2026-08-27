from __future__ import annotations

from collections.abc import Mapping, Sequence
from enum import Enum
from pathlib import Path
from typing import Any, Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict

from index_energia.errors import DataConversionError, MissingOptionalDependencyError

DataT = TypeVar("DataT")
Aggregation = Literal["sum", "mean", "min", "max", "count"]


class SdkResponse(BaseModel, Generic[DataT]):
    """Typed API envelope with optional in-memory data helpers."""

    model_config = ConfigDict(extra="allow")

    success: bool
    data: DataT | None = None
    detail: str | None = None
    code: str | None = None
    status_code: int = 200

    def to_dict(self) -> Any:
        """Return the response data as Python dictionaries and lists."""
        return self._plain(self.data)

    def to_records(self, path: str | None = None) -> list[dict[str, Any]]:
        """Return a tabular collection without performing another API request."""
        selected = self._select(path)
        if not isinstance(selected, list):
            is_flat_mapping = isinstance(selected, dict) and all(
                not isinstance(value, (dict, list)) for value in selected.values()
            )
            if is_flat_mapping:
                return [selected]
            raise DataConversionError(
                "The selected value is not tabular. Pass path='field.to.collection'."
            )

        records: list[dict[str, Any]] = []
        for item in selected:
            if isinstance(item, dict):
                records.append(item)
            else:
                records.append({"value": item})
        return records

    def to_dataframe(self, path: str | None = None) -> Any:
        """Convert selected records to pandas.DataFrame."""
        pandas = self._require_pandas()
        return pandas.DataFrame.from_records(self.to_records(path))

    def aggregate(
        self,
        *,
        group_by: str | Sequence[str],
        aggregations: Mapping[str, Aggregation],
        path: str | None = None,
    ) -> Any:
        """Group records and apply common pandas aggregations."""
        frame = self.to_dataframe(path)
        grouped = frame.groupby(group_by, dropna=False).agg(dict(aggregations))
        return grouped.reset_index()

    def to_excel(
        self,
        path: str | Path,
        *,
        sheet_name: str = "Index Energia",
        data_path: str | None = None,
    ) -> Path:
        """Export selected records to an XLSX file and return its path."""
        output = Path(path)
        self.to_dataframe(data_path).to_excel(output, sheet_name=sheet_name, index=False)
        return output

    def _select(self, path: str | None) -> Any:
        selected = self.to_dict()
        if path:
            for segment in path.split("."):
                if not isinstance(selected, dict) or segment not in selected:
                    raise DataConversionError(f"Data path not found: {path}")
                selected = selected[segment]
            return selected

        if isinstance(selected, dict) and isinstance(selected.get("data"), list):
            return selected["data"]
        return selected

    @staticmethod
    def _plain(value: Any) -> Any:
        if isinstance(value, BaseModel):
            return SdkResponse._plain(value.model_dump(mode="python"))
        if isinstance(value, Enum):
            return value.value
        if isinstance(value, list):
            return [SdkResponse._plain(item) for item in value]
        if isinstance(value, dict):
            return {key: SdkResponse._plain(item) for key, item in value.items()}
        return value

    @staticmethod
    def _require_pandas() -> Any:
        try:
            import pandas
        except ImportError as exc:
            raise MissingOptionalDependencyError(
                'Install data helpers with: pip install "index-energia[pandas]"'
            ) from exc
        return pandas
