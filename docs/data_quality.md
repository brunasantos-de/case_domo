# Data Quality — FinBank

## Metodologia

A validação de qualidade ocorre em duas etapas:

1. **Pré-ingestão** — via classe `DataQuality.py` nos notebooks de ingestão,
   antes de carregar os dados no DuckDB
2. **Pós-transformação** — via testes do dbt nos modelos de staging e marts

---

## Problemas Encontrados na Fonte

### raw.clientes — 300 registros

| Check | Resultado | Decisão |
|---|---|---|
| Nulos em id_cliente | 0 nulos | OK |
| Nulos em segmento | 0 nulos | OK |
| Nulos em score_credito | 0 nulos | OK |
| Duplicatas em id_cliente | 0 duplicatas | OK |
| Valores aceitos em segmento | pj, varejo, alta_renda | OK |
| Range score_credito [300, 900] | 0 fora do range | OK |

**Conclusão:** tabela mais limpa da fonte. Nenhum tratamento necessário na ingestão.

---

### raw.transacoes — 1020 registros

| Check | Resultado | Decisão |
|---|---|---|
| Nulos em id_transacao | 0 nulos | OK |
| Nulos em id_cliente | 0 nulos | OK |
| Nulos em tipo | 0 nulos | OK |
| Nulos em valor | **21 nulos (2,1%)** | WARN — registros removidos no staging |
| Duplicatas em id_transacao | **20 duplicatas** | WARN — removidas via ROW_NUMBER() no staging |
| Valores aceitos em tipo | credito, debito | OK |
| Range valor [0, 500.000] | **2 outliers extremos** | WARN — isolados com flag_outlier no staging |

**Detalhamento dos outliers:**
- Transação com valor R$ 999.999 — provável erro de digitação ou dado sintético
- Transação com valor R$ 250.000 — acima do padrão, merece investigação

**Decisão técnica:** dados brutos entram na Raw sem alteração. Os problemas são
tratados na camada staging do dbt, mantendo rastreabilidade total do dado original.

---

### raw.cartao — 300 registros

| Check | Resultado | Decisão |
|---|---|---|
| Nulos em id_cliente | 0 nulos | OK |
| Nulos em valor_fatura | 0 nulos | OK |
| Nulos em dias_atraso | 0 nulos | OK |
| Duplicatas em id_cliente | 0 duplicatas | OK |
| Valores aceitos em dias_atraso | 0, 5, 10, 30, 60 | OK |
| Range valor_fatura [0.01, 50.000] | 0 fora do range | OK |

**Observação:** `dias_atraso` assume apenas 5 valores discretos — comporta-se como
uma variável categórica (bucket), não numérica contínua. Tratado como categoria no staging.

**Conclusão:** tabela mais limpa da fonte. Nenhum tratamento necessário na ingestão.

---

## Tratamentos Aplicados no Staging

### stg_transacoes
| Problema | Tratamento |
|---|---|
| 21 nulos em valor | Registros removidos via `WHERE valor IS NOT NULL` |
| 20 duplicatas em id_transacao | Removidas via `ROW_NUMBER() OVER (PARTITION BY id_transacao)` mantendo o primeiro registro |
| 2 outliers (valor > 100.000) | Mantidos na análise com `flag_outlier = TRUE` para investigação |

### stg_clientes
| Problema | Tratamento |
|---|---|
| Segmento com variação de case | Padronizado via `lower(trim(segmento))` |

### stg_cartao
| Problema | Tratamento |
|---|---|
| dias_atraso numérico discreto | Convertido para categoria via CASE WHEN |

---

## Testes dbt — Resultados

| Modelo | Teste | Resultado |
|---|---|---|
| stg_clientes | not_null(id_cliente) | PASS |
| stg_clientes | unique(id_cliente) | PASS |
| stg_clientes | not_null(segmento) | PASS |
| stg_clientes | accepted_values(segmento) | PASS |
| stg_clientes | not_null(score_credito) | PASS |
| stg_transacoes | not_null(id_transacao) | PASS |
| stg_transacoes | unique(id_transacao) | PASS |
| stg_transacoes | not_null(id_cliente) | PASS |
| stg_transacoes | not_null(valor) | PASS |
| stg_transacoes | accepted_values(tipo) | PASS |
| stg_cartao | not_null(id_cliente) | PASS |
| stg_cartao | unique(id_cliente) | PASS |
| stg_cartao | not_null(valor_fatura) | PASS |
| stg_cartao | accepted_values(dias_atraso) | PASS |
| mart_risco_cliente | not_null(id_cliente) | PASS |
| mart_risco_cliente | unique(id_cliente) | PASS |
| mart_risco_cliente | not_null(segmento) | PASS |
| mart_risco_cliente | not_null(score_credito) | PASS |
| mart_risco_cliente | accepted_values(nivel_risco) | PASS |
| mart_transacoes | not_null(id_transacao) | PASS |
| mart_transacoes | unique(id_transacao) | PASS |
| mart_transacoes | not_null(id_cliente) | PASS |
| mart_transacoes | not_null(valor) | PASS |
| mart_inadimplencia | not_null(segmento) | PASS |
| mart_inadimplencia | unique(segmento) | PASS |

---

## Impacto no Negócio

| Problema | Volume | Impacto Estimado |
|---|---|---|
| Nulos em valor (transacoes) | 21 registros (2,1%) | Subnotificação de volume transacionado |
| Duplicatas em id_transacao | 20 registros | Dupla contagem de transações sem tratamento |
| Outliers de valor | 2 registros | Distorção de ticket médio e totais se não isolados |
| dias_atraso como numérico | 300 registros | Médias sem sentido real (ex: média de 17,5 dias não existe como bucket) |