# Index Energia Python SDK

SDK Python tipado para a [API Index Energia Developers](https://developers.indexenergia.com.br).

> Versão atual: `1.0.1`, publicada no [PyPI](https://pypi.org/project/index-energia/).

## Requisitos

- Python 3.10 ou superior
- Uma API key da plataforma Developers, normalmente iniciada por `ie_live_`

## Instalação

```bash
python -m pip install index-energia
```

Para pandas e exportação Excel:

```bash
python -m pip install "index-energia[pandas]"
```

## Desenvolvimento local

Para desenvolvimento:

```bash
python -m pip install -e ".[dev]"
```

Para executar as demonstrações analíticas:

```bash
python -m pip install -e ".[examples]"
```

## Autenticação

Passe a chave explicitamente:

```python
from index_energia import IndexEnergia

sdk = IndexEnergia(api_key="ie_live_...")
```

Ou configure `API_KEY_SECRET` no ambiente:

```powershell
$env:API_KEY_SECRET = "ie_live_..."
```

```python
from index_energia import IndexEnergia

sdk = IndexEnergia()
```

A chave é enviada como `Authorization: Bearer <segredo>` e nunca deve ser gravada no código.

## Uso básico

```python
from index_energia import (
    DailyMonthlyHourlyPeriod,
    IndexEnergia,
    Submarket,
)

with IndexEnergia() as sdk:
    response = sdk.ccee.pld.prices(
        limit=30,
        period=DailyMonthlyHourlyPeriod.DAILY,
        submarket=Submarket.SE,
    )

    for row in response.data.data if response.data else []:
        print(row.date, row.submarket, row.price)
```

Todos os métodos retornam `SdkResponse[T]`. O envelope preserva:

- `success`
- `data` fortemente tipado
- `detail`
- `code`
- `status_code`

## Categorias

```python
sdk.ccee.pld.prices(...)
sdk.ccee.pld.average(...)

sdk.ons.cmo.prices(...)
sdk.ons.cmo.average(...)
sdk.ons.generation.hourly(...)
sdk.ons.load.average(...)
sdk.ons.load.decomp.weekly_summary(...)
sdk.ons.hydrology.rain_forecast(...)
sdk.ons.reservoirs.daily(...)
```

A lista completa está em [docs/API_REFERENCE.md](docs/API_REFERENCE.md).

## Exemplos de mercado

A pasta [examples](examples/README.md) contém scripts executáveis para consultar dados tipados e construir análises de PLD, CMO, carga, geração, ENA e reservatórios. Os exemplos geram DataFrames, planilhas e gráficos sem repetir requisições para transformar o mesmo resultado.

## Versionamento por endpoint

Cada chamada escolhe sua própria versão:

```python
generation = sdk.ons.generation.hourly(version="v1")
reservoirs = sdk.ons.reservoirs.daily(reservoir="GARIBALDI", version="v1")
```

Isso permite que um endpoint evolua para `v2` sem forçar a migração simultânea dos demais. Consulte [docs/VERSIONING.md](docs/VERSIONING.md).

## pandas, agregações e Excel

Uma resposta tabular pode ser reutilizada sem nova requisição:

```python
response = sdk.ccee.pld.prices(
    limit=90,
    period=DailyMonthlyHourlyPeriod.DAILY,
)

records = response.to_records()
frame = response.to_dataframe()
summary = response.aggregate(
    group_by="submarket",
    aggregations={"price": "mean"},
)
response.to_excel("pld.xlsx", sheet_name="PLD")
```

Em payloads aninhados, selecione a coleção:

```python
frame = response.to_dataframe(path="data")
```

O núcleo do SDK não depende de pandas. Sem o extra instalado, os helpers informam o comando necessário.

## Tratamento de erros

```python
from index_energia import AuthenticationError, RateLimitError

try:
    result = sdk.ons.cmo.prices(days=7)
except AuthenticationError as error:
    print(error.code, error.request_id)
except RateLimitError as error:
    print(error.status_code, error.detail)
```

Há exceções específicas para 400, 401, 403, 404, 422, 429 e 5xx.

## Desenvolvimento

```bash
python -m pytest
python -m ruff check .
python -m mypy src tests examples
python -m build
python -m twine check dist/*
```

A arquitetura está descrita em [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Regras para agentes de IA estão em [docs/AI_CONTEXT.md](docs/AI_CONTEXT.md).
