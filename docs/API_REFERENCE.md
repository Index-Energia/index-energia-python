# API Reference

All methods below support `version="v1"` and return `SdkResponse[TypedData]`.

## CCEE

### PLD

- `sdk.ccee.pld.prices(limit, period, submarket=None, version="v1")`
- `sdk.ccee.pld.average(limit, period, version="v1")`

## ONS

### CMO

- `sdk.ons.cmo.prices(days, frequency="hourly", submarket=None, version="v1")`
- `sdk.ons.cmo.average(limit, period, version="v1")`

### Generation

- `sdk.ons.generation.average(power_source=None, version="v1")`
- `sdk.ons.generation.hourly(submarket="SU", power_source="wind", version="v1")`
- `sdk.ons.generation.average_by_submarket_by_period(...)`
- `sdk.ons.generation.consolidated_by_source(...)`
- `sdk.ons.generation.weol_weekly_forecast(submarket=None, version="v1")`
- `sdk.ons.generation.weol_summary_forecast(version="v1")`

### Load

- `sdk.ons.load.average(version="v1")`
- `sdk.ons.load.by_submarket(submarket, version="v1")`
- `sdk.ons.load.dessem_projection(submarket, version="v1")`
- `sdk.ons.load.pen_projection(submarket, mode="monthly", version="v1")`
- `sdk.ons.load.average_last_days(days, submarket=None, version="v1")`
- `sdk.ons.load.program_daily(submarket, limit, version="v1")`
- `sdk.ons.load.program_hourly(submarket, limit, version="v1")`
- `sdk.ons.load.balance(days, variables=(), variant="raw", version="v1")`
- `sdk.ons.load.modulation(submarket, period="daily", limit=30, version="v1")`
- `sdk.ons.load.modulation_summary(submarket, variant="summary", version="v1")`
- `sdk.ons.load.average_by_submarket_by_period(...)`
- `sdk.ons.load.hourly_monthly_average(submarket, version="v1")`

### Decomp

- `sdk.ons.load.decomp.weekly_summary(week=None, revision=None, version="v1")`
- `sdk.ons.load.decomp.monthly_summary(version="v1")`

### Hydrology

- `sdk.ons.hydrology.weekly_flows(version="v1")`
- `sdk.ons.hydrology.weekly_flows_history(version="v1")`
- `sdk.ons.hydrology.ena_submarket(submarket, days=7, variant="ena_armazenavel", version="v1")`
- `sdk.ons.hydrology.ena_submarket_monthly(submarket, months=7, version="v1")`
- `sdk.ons.hydrology.rain_forecast(model=None, version="v1")`
- `sdk.ons.hydrology.rain_forecast_sum(model="ETA", version="v1")`
- `sdk.ons.hydrology.ena_weekly_tracking(variant="absolute", version="v1")`
- `sdk.ons.hydrology.ena_tracking_by(variant="bacia", version="v1")`
- `sdk.ons.hydrology.monthly_flow_forecast(variant="percentage_mlt", version="v1")`

### Reservoirs

- `sdk.ons.reservoirs.overview(version="v1")`
- `sdk.ons.reservoirs.history(version="v1")`
- `sdk.ons.reservoirs.history_full(submarket=None, frequency="monthly", limit=0, version="v1")`
- `sdk.ons.reservoirs.daily(reservoir, days=7, version="v1")`
- `sdk.ons.reservoirs.earm_and_ena_tracking(version="v1")`
- `sdk.ons.reservoirs.hourly_analysis(version="v1")`
- `sdk.ons.reservoirs.hourly_tracking(...)`
- `sdk.ons.reservoirs.search_hourly_tracking(...)`

Python signatures and enum values in the editor are authoritative for call syntax. Backend Developers DTOs remain authoritative for the wire contract.
