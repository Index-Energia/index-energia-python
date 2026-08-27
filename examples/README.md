# SDK Examples

Esta pasta pertence ao repositório do SDK por três motivos:

- os exemplos evoluem junto com a API pública e são validados pelo mesmo CI;
- usuários encontram demonstrações logo após instalar ou clonar o pacote;
- nenhum código de demonstração entra no namespace importável `index_energia`.

Os scripts chamam a API real e exigem `API_KEY_SECRET`. Nenhum deles executa requisições durante importação ou ao usar `--help`.

## Preparação

Na raiz do SDK:

```bash
python -m pip install -e ".[examples]"
```

No PowerShell:

```powershell
$env:API_KEY_SECRET = "ie_live_..."
```

As planilhas e imagens são gravadas por padrão em `examples/output/`, que não é versionada.

## Quickstart tipado

Consulta PLD e CMO diário usando enums, autocomplete e respostas Pydantic, sem pandas:

```bash
python examples/quickstart.py --days 7 --submarket SE
```

Use `python examples/quickstart.py --help` para visualizar todos os argumentos.

## Spread PLD-CMO

Cruza séries diárias, calcula spread absoluto e percentual, média móvel, correlação e gera planilha e gráfico:

```bash
python examples/pld_cmo_spread.py --days 90 --submarket SE
```

## Carga versus PLD

Combina carga média com PLD diário, separa observações de carga projetada e calcula correlação apenas sobre dados observados:

```bash
python examples/load_price_correlation.py --days 180 --submarket SE
```

## Monitor hidrológico ENA-EARM

Une ENA armazenável em `% MLT` e histórico de energia armazenada, com médias e variação de sete dias:

```bash
python examples/hydrology_reservoir_monitor.py --days 180 --submarket SE
```

## Relatório diário multissetorial

Faz uma requisição para cada conjunto de dados e monta um workbook com resumo executivo, PLD, CMO, carga e geração:

```bash
python examples/daily_market_report.py --days 30 --submarket SE
```

## Saída customizada

Os exemplos analíticos aceitam `--output-dir`:

```bash
python examples/pld_cmo_spread.py --output-dir ./meus-relatorios
```

Os indicadores são demonstrações técnicas e não constituem recomendação de comercialização, operação ou investimento.
