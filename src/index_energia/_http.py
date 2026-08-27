from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError

from index_energia.errors import (
    ApiError,
    AuthenticationError,
    AuthorizationError,
    BadRequestError,
    NotFoundError,
    RateLimitError,
    ResponseValidationError,
    ServerError,
    ValidationError,
)
from index_energia.response import SdkResponse

DataT = TypeVar("DataT", bound=BaseModel)


class HttpTransport:
    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        timeout: float | httpx.Timeout,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._client = httpx.Client(
            base_url=base_url.rstrip("/"),
            timeout=timeout,
            transport=transport,
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "index-energia-python/0.1.0",
            },
        )

    def close(self) -> None:
        self._client.close()

    def get(
        self,
        path: str,
        *,
        params: dict[str, Any],
        data_type: type[DataT],
    ) -> SdkResponse[DataT]:
        response = self._client.get(path, params=self._serialize_params(params))
        payload = self._read_payload(response)

        if response.is_error or payload.get("success") is False:
            self._raise_api_error(response, payload)

        try:
            typed_payload = dict(payload)
            response_data = typed_payload.get("data")
            typed_payload["data"] = (
                data_type.model_validate(response_data) if response_data is not None else None
            )
            return SdkResponse[DataT].model_validate(typed_payload)
        except PydanticValidationError as exc:
            raise ResponseValidationError(
                f"Response from {path} does not match the documented contract: {exc}"
            ) from exc

    @staticmethod
    def _serialize_params(params: dict[str, Any]) -> dict[str, Any]:
        serialized: dict[str, Any] = {}
        for key, value in params.items():
            if value is None:
                continue
            if isinstance(value, Enum):
                serialized[key] = value.value
            elif isinstance(value, (date, datetime)):
                serialized[key] = value.isoformat()
            elif isinstance(value, (list, tuple)):
                serialized[key] = [item.value if isinstance(item, Enum) else item for item in value]
            else:
                serialized[key] = value
        return serialized

    @staticmethod
    def _read_payload(response: httpx.Response) -> dict[str, Any]:
        try:
            payload = response.json()
        except ValueError as exc:
            raise ResponseValidationError(
                f"API returned invalid JSON with HTTP {response.status_code}."
            ) from exc
        if not isinstance(payload, dict):
            raise ResponseValidationError("API response must be a JSON object.")
        return payload

    @staticmethod
    def _raise_api_error(response: httpx.Response, payload: dict[str, Any]) -> None:
        status_code = response.status_code
        detail = str(payload.get("detail") or response.reason_phrase or "API request failed")
        code = payload.get("code")
        request_id = response.headers.get("x-request-id") or response.headers.get("trace-id")
        error_type: type[ApiError]
        if status_code == 400:
            error_type = BadRequestError
        elif status_code == 401:
            error_type = AuthenticationError
        elif status_code == 403:
            error_type = AuthorizationError
        elif status_code == 404:
            error_type = NotFoundError
        elif status_code == 422:
            error_type = ValidationError
        elif status_code == 429:
            error_type = RateLimitError
        elif status_code >= 500:
            error_type = ServerError
        else:
            error_type = ApiError
        raise error_type(
            detail,
            status_code=status_code,
            code=str(code) if code is not None else None,
            request_id=request_id,
            response_data=payload.get("data"),
        )
