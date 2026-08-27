# Architecture

## Public surface

`IndexEnergia` owns one synchronous `httpx.Client` and exposes domain resources:

```text
IndexEnergia
├── ccee
│   └── pld
└── ons
    ├── cmo
    ├── generation
    ├── load
    │   └── decomp
    ├── hydrology
    └── reservoirs
```

The client is a context manager and should be closed after use.

## Layers

### Client

`src/index_energia/client.py` resolves configuration and builds the resource graph. API key precedence is:

1. `IndexEnergia(api_key=...)`
2. `API_KEY_SECRET`

### Transport

`src/index_energia/_http.py` owns HTTP details:

- Bearer authentication
- base URL and timeout
- query serialization
- response envelope validation
- status-to-exception mapping
- injectable `httpx.BaseTransport` for tests

Resources must not duplicate those concerns.

### Resources

Files under `src/index_energia/resources/` expose user workflows. Methods use keyword-only query parameters and accept `version="v1"` independently.

### Models

Wire contracts live under `src/index_energia/models/v1/`. They use Pydantic v2, preserve unknown response fields for forward compatibility and validate all documented fields.

### Response and data helpers

`SdkResponse[T]` preserves the API envelope. `to_records`, `to_dataframe`, `aggregate` and `to_excel` operate on the already downloaded payload.

When no path is provided, a payload field named `data` containing a list is selected automatically. Complex nested payloads require an explicit path or domain-specific handling.

## Dependency policy

Core dependencies are only `httpx` and `pydantic`. `pandas` and `openpyxl` are optional extras. Build and quality tools are development extras.

## Out of scope

- Local cache
- Async client
- Automatic retries beyond behavior provided by the transport stack
- Automatic PyPI publication
