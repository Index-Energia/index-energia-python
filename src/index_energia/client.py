from __future__ import annotations

import os
from types import TracebackType

import httpx

from index_energia._http import HttpTransport
from index_energia.errors import ConfigurationError
from index_energia.resources.generation import GenerationResource
from index_energia.resources.hydrology import HydrologyResource
from index_energia.resources.load import LoadResource
from index_energia.resources.pricing import CmoResource, PldResource
from index_energia.resources.reservoirs import ReservoirsResource

DEFAULT_BASE_URL = "https://api.indexenergia.com.br"


class CceeResources:
    def __init__(self, transport: HttpTransport) -> None:
        self.pld = PldResource(transport)


class OnsResources:
    def __init__(self, transport: HttpTransport) -> None:
        self.cmo = CmoResource(transport)
        self.generation = GenerationResource(transport)
        self.hydrology = HydrologyResource(transport)
        self.load = LoadResource(transport)
        self.reservoirs = ReservoirsResource(transport)


class IndexEnergia:
    """Synchronous client for the Index Energia Developers API."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float | httpx.Timeout = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        resolved_api_key = api_key or os.getenv("API_KEY_SECRET")
        if not resolved_api_key:
            raise ConfigurationError(
                "API key is required. Pass api_key or set API_KEY_SECRET."
            )

        self._transport = HttpTransport(
            api_key=resolved_api_key,
            base_url=base_url,
            timeout=timeout,
            transport=transport,
        )
        self.ccee = CceeResources(self._transport)
        self.ons = OnsResources(self._transport)

    def close(self) -> None:
        self._transport.close()

    def __enter__(self) -> IndexEnergia:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()
