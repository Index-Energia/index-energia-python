# Versioning

The SDK has two independent version dimensions.

## Package version

The package follows SemVer in `pyproject.toml`:

- patch: fixes without intended public API changes
- minor: backward-compatible features and endpoint additions
- major: breaking Python API changes

## Developers API version

Every endpoint method accepts its own `version` argument:

```python
sdk.ons.generation.hourly(version="v1")
sdk.ons.reservoirs.daily(reservoir="GARIBALDI", version="v1")
```

There is deliberately no global API version in `IndexEnergia`. Different endpoints can migrate on different schedules.

## Adding v2

1. Keep existing v1 models unchanged.
2. Add v2 models under `models/v2/<domain>.py`.
3. Extend only the affected resource method.
4. Use overloads with `Literal["v1"]` and `Literal["v2"]` if return types differ.
5. Dispatch internally by version.
6. Test both versions and document migration differences.

Removing a supported endpoint version is a breaking SDK change unless the upstream API version is no longer available.
