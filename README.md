# FinBank — Engenharia de Dados Analytics

Desafio técnico de engenharia de dados e analytics para um banco digital fictício.
Pipeline completo de ingestão, transformação e visualização de dados com foco em
geração de insights e análise de risco de crédito.

---

## Estrutura do Repositório

├── custom_class/
│   ├── ConexaoDuckDB.py     # Conexão e ingestão no DuckDB via Polars
│   ├── DataQuality.py       # Validações de qualidade de dados
│   └── SendEmail.py         # Notificação de erro e callback Airflow
├── dags/
│   └── dag_finbank.py       # DAG Airflow orquestrando os notebooks
├── data/
│   └── .gitkeep             # Pasta reservada para os dados (não commitados)
├── ingestion/
│   ├── 01_ingest_clientes.ipynb
│   ├── 02_ingest_transacoes.ipynb
│   └── 03_ingest_cartao.ipynb
├── transform/
│   └── finbank/             # Projeto dbt
│       ├── dbt_project.yml
│       └── models/
│           ├── staging/     # stg_clientes, stg_transacoes, stg_cartao
│           └── marts/       # mart_risco_cliente, mart_transacoes, mart_inadimplencia
├── tests/
│   └── 01_eda_finbank.ipynb # Exploração e discovery dos dados
├── dashboard/
│   └── finbank.pbix         # Dashboard Power BI
├── docs/
│   ├── arquitetura.md       # Arquitetura e decisões técnicas
│   ├── dicionario_dados.md  # Dicionário de dados de todas as camadas
│   └── data_quality.md      # Problemas encontrados e tratamentos aplicados
├── .env.example             # Exemplo de variáveis de ambiente
├── .gitignore
├── requirements.txt
└── README.md

---

## Pré-requisitos

### Software obrigatório

| Software | Versão | Download |
|---|---|---|
| Python | 3.11.9 | https://www.python.org/downloads/release/python-3119/ |
| Git | qualquer | https://git-scm.com/downloads |
| Power BI Desktop | qualquer | https://powerbi.microsoft.com/pt-br/desktop/ |
| DuckDB ODBC Driver | qualquer | https://duckdb.org/docs/installation/odbc |

### Bibliotecas Python (instaladas via requirements.txt)

| Biblioteca | Finalidade |
|---|---|
| pandas | Leitura e manipulação de dados |
| polars | Leitura do Excel e inferência de schema nas custom classes |
| duckdb | Banco de dados analítico embarcado |
| dbt-core 1.11.11 | Transformação e modelagem analítica |
| dbt-duckdb 1.10.1 | Adapter dbt para DuckDB |
| papermill | Execução parametrizada de notebooks (Airflow) |
| great-expectations | Validação de qualidade de dados |
| python-dotenv | Gerenciamento de variáveis de ambiente |
| openpyxl | Leitura de arquivos Excel |
| pyarrow | Serialização de dados para Polars |
| fastexcel | Leitura rápida de Excel via Polars |
| xlsx2csv | Conversão de Excel para CSV |

---

### 1. Clone o repositório

```bash
git clone https://github.com/brunasantos-de/case_domo.git
cd case_domo
```

### 2. Coloque o arquivo de dados

Copie o arquivo `desafio_dados_finbank_dirty.xlsx` para a pasta `data/`:
data/desafio_dados_finbank_dirty.xlsx

### 3. Crie o ambiente virtual com Python 3.11

```bash
# Windows
py -3.11 -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3.11 -m venv .venv
source .venv/bin/activate
```

### 4. Instale as dependências

```bash
pip install -r requirements.txt
pip install xlsx2csv fastexcel pyarrow
```

### 5. Configure as variáveis de ambiente

Copie o arquivo de exemplo e preencha:

```bash
cp .env.example .env
```

Conteúdo do `.env`:

EMAIL_SENDER=seu_email@dominio.com
EMAIL_PASSWORD=sua_senha
EMAIL_RECIPIENTS=destinatario@dominio.com

### 6. Execute os notebooks de ingestão

> ATENCAO: Execute um notebook por vez — feche o anterior antes de abrir o próximo.
> Abrir múltiplos notebooks simultaneamente causa conflito de conexão no DuckDB.

No VSCode, abra cada notebook, selecione o kernel `.venv (Python 3.11)` e clique em **Run All**:

[ConexaoDuckDB] Tabela raw.xxx criada com sucesso.

### 7. Execute o dbt

```bash
cd transform/finbank
dbt run --full-refresh --no-partial-parse
dbt test
```

Resultado esperado:

Completed successfully
Done. PASS=25 WARN=0 ERROR=0 SKIP=0 TOTAL=25

### 8. Abra o dashboard no Power BI

Abre o arquivo `dashboard/finbank.pbix` no Power BI Desktop.

Se os dados não carregarem automaticamente, atualize a fonte de dados:
- **Transformar dados** → **Configurações da fonte de dados**
- Atualiza o caminho para o arquivo `data/finbank.duckdb` na sua máquina
- String de conexão ODBC:

Driver={DuckDB Driver};Database=<caminho_completo>/data/finbank.duckdb;access_mode=read_only

---

## Arquitetura

Excel → Python/Polars → DuckDB Raw → dbt Staging → dbt Marts → Power BI

Veja detalhes em [docs/arquitetura.md](docs/arquitetura.md).

---

## Modelos dbt

| Camada | Modelo | Materialização | Descrição |
|---|---|---|---|
| Staging | stg_clientes | view | Clientes padronizados |
| Staging | stg_transacoes | view | Transações limpas e sem duplicatas |
| Staging | stg_cartao | view | Cartão com categoria de atraso |
| Marts | mart_risco_cliente | table | Risco consolidado por cliente |
| Marts | mart_transacoes | table | Transações enriquecidas |
| Marts | mart_inadimplencia | table | Inadimplência agregada por segmento |

---

## Principais Insights

### 1. Varejo concentra o maior risco
O segmento varejo apresenta o maior percentual de inadimplência e o maior
atraso médio em dias entre os 3 segmentos analisados.

### 2. Alta Renda com menor score de crédito
Contra-intuitivamente, o segmento alta_renda apresenta o menor score médio
de crédito — possível inconsistência nos dados ou perfil de risco elevado
mascarado pela renda declarada.

### 3. Outliers críticos em transações
2 transações com valores de R$ 999.999 e R$ 250.000 foram identificadas
e isoladas com `flag_outlier = TRUE`. Valores fora do padrão que merecem
investigação de fraude ou erro de registro.

### 4. dias_atraso é categórico
O campo `dias_atraso` assume apenas 5 valores discretos (0, 5, 10, 30, 60),
comportando-se como um bucket categórico e não uma medida contínua.
Tratado como categoria na camada staging.

---

## Data Quality

25 testes dbt passando com 0 falhas. Veja o relatório completo em
[docs/data_quality.md](docs/data_quality.md).

---

## Documentação

- [Arquitetura](docs/arquitetura.md) — diagrama do pipeline e decisões técnicas
- [Dicionário de Dados](docs/dicionario_dados.md) — descrição de todas as colunas
- [Data Quality](docs/data_quality.md) — problemas encontrados e tratamentos

---

## Autora

Bruna Santos