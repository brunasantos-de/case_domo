# Arquitetura do Pipeline — FinBank

## Visão Geral

Pipeline de engenharia de dados analítico construído para o desafio técnico FinBank.
Ingere dados de um Excel com 3 sheets, armazena em DuckDB, transforma via dbt
e expõe os resultados em dashboard Power BI.

---

## Diagrama de Fluxo

Excel (3 sheets)
│
▼
[Python + Polars]         ← custom_class/ConexaoDuckDB.py
│                   ← custom_class/DataQuality.py
▼
DuckDB — camada Raw
raw.clientes
raw.transacoes
raw.cartao
│
▼
[dbt-core + dbt-duckdb]
│
├── Staging (views)
│     stg_clientes
│     stg_transacoes
│     stg_cartao
│
└── Marts (tables)
mart_risco_cliente
mart_transacoes
mart_inadimplencia
│
▼
[Power BI Desktop]
Conexão ODBC → read_only
5 páginas de dashboard
│
▼
Insights de negócio
---

## Camadas

### Raw
Dados ingeridos diretamente do Excel sem nenhum tratamento.
Preserva o estado original para rastreabilidade e reprocessamento.

### Staging
Limpeza e padronização dos dados brutos.
- Remoção de nulos e duplicatas
- Padronização de strings (lower + trim)
- Criação de colunas derivadas (flags, categorias, faixas)
- Materializada como **view** — sem custo de armazenamento

### Marts
Modelos analíticos prontos para consumo.
- Joins entre tabelas de staging
- Agregações e métricas de negócio
- Materializada como **table** — performance para o dashboard

---

## Decisões Técnicas

### DuckDB em vez de MySQL/PostgreSQL
DuckDB é um banco analítico embarcado — não requer servidor, roda como arquivo local
e tem performance superior para queries analíticas. Ideal para o contexto do desafio.

### Polars em vez de pandas
Polars foi usado nas custom classes para leitura do Excel e inferência de schema.
Performance superior e API mais expressiva para transformações colunares.

### Conexão nativa DuckDB em vez de SQLAlchemy
O SQLAlchemy mantém um pool de conexões abertas, o que conflita com o comportamento
do DuckDB (uma conexão de escrita por vez). A conexão nativa com `with duckdb.connect()`
fecha automaticamente ao sair do bloco, eliminando o problema.

### warn_only=True no DataQuality para transacoes
As anomalias em `transacoes` (21 nulos, 20 duplicatas, 2 outliers) são conhecidas
e documentadas. O dado bruto entra na Raw preservando o estado original —
o tratamento ocorre no dbt/staging, mantendo rastreabilidade total.

### Notebooks isolados
Cada notebook de ingestão roda de forma independente. Abrir múltiplos notebooks
simultaneamente no VSCode trava o kernel do Jupyter com Python 3.11 + DuckDB.
A DAG do Airflow garante a execução sequencial em produção.

### Power BI via ODBC read_only
O Power BI abre múltiplas conexões simultâneas ao carregar tabelas.
O modo `access_mode=read_only` do DuckDB permite múltiplas conexões de leitura
sem conflito.

---

## Orquestração

O Airflow orquestra os notebooks de ingestão via `PapermillOperator`,
garantindo execução sequencial com rastreabilidade via notebook de saída histórico.
ingest_clientes → ingest_transacoes → ingest_cartao

Em caso de falha, o callback `failure_email` dispara notificação via `SendEmail.py`.

---

## Tecnologias

| Componente | Tecnologia | Versão |
|---|---|---|
| Linguagem | Python | 3.11.9 |
| Banco de dados | DuckDB | 1.5.3 |
| Transformação | dbt-core | 1.11.11 |
| Adapter dbt | dbt-duckdb | 1.10.1 |
| Dataframe | Polars | latest |
| Dashboard | Power BI Desktop | latest |
| Orquestração | Apache Airflow | — |
| OS | Windows 11 | — |
| IDE | VSCode | — |