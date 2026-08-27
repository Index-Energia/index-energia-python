# AI Context

## Identity

- Project: Index Energia Python SDK
- Distribution: `index-energia`
- Import: `index_energia`
- Main class: `IndexEnergia`
- Upstream API: `IndexEnergia.Developers`
- Production base URL: `https://api.indexenergia.com.br`
- Authentication: `Authorization: Bearer <API_KEY_SECRET>`
- Current SDK version: `0.1.0`
- Current API version: `v1`, selected independently on every endpoint

## Hard boundaries

- Never expose or persist an API key.
- Never replace versioned DTOs in place.
- Never make pandas a core dependency.
- Never add local cache without an explicit requirement.

## Contract lookup

Wire names use `snake_case`. The API envelope is:

```json
{
    "success": true,
    "data": {},
    "detail": null,
    "code": null,
    "status_code": 200
}
```

## Code map

- `client.py`: configuration and resource tree
- `_http.py`: auth, HTTP, serialization and errors
- `errors.py`: public exception hierarchy
- `response.py`: generic envelope and in-memory data helpers
- `enums.py`: public query and response enums
- `models/v1/`: versioned wire DTOs
- `resources/`: endpoint methods grouped by domain
- `tests/`: production-free tests using `httpx.MockTransport`
- `examples/`: executable market analyses using only the public SDK
