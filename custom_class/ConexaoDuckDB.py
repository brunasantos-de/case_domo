# =============================================================================
# ConexaoDuckDB.py
#
# Classe de conexão e ingestão de dados no DuckDB.
#
# O DuckDB foi escolhido por ser um banco analítico embarcado — sem necessidade
# de servidor, ideal para o contexto deste desafio técnico.
#
# Decisões técnicas:
#   - Uso de Polars para leitura e inferência de schema, aproveitando sua
#     performance superior ao pandas em operações analíticas
#   - Conexão gerenciada com `with duckdb.connect()` para garantir fechamento
#     automático e evitar conflitos de conexão simultânea
#   - Métodos isolados por responsabilidade: create_table, insert_dataframe
#     e query — facilitando rastreabilidade e manutenção
#
# Autor: Bruna Santos
# =============================================================================


import traceback
import duckdb
import polars as pl


class ConexaoDuckDB:

    def __init__(self, db_path: str):
        try:
            self.db_path = db_path
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise

    def create_table(self, df: pl.DataFrame, schema: str, table: str) -> None:
        try:
            with duckdb.connect(self.db_path) as con:
                con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
                con.execute(f"DROP TABLE IF EXISTS {schema}.{table}")
                con.execute(
                    f"CREATE TABLE {schema}.{table} AS SELECT * FROM df"
                )
            print(f"[ConexaoDuckDB] Tabela {schema}.{table} criada com sucesso.")
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise

    def insert_dataframe(self, df: pl.DataFrame, schema: str, table: str) -> None:
        try:
            with duckdb.connect(self.db_path) as con:
                con.execute(
                    f"INSERT INTO {schema}.{table} SELECT * FROM df"
                )
            print(f"[ConexaoDuckDB] {len(df)} linhas inseridas em {schema}.{table}.")
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise

    def query(self, sql: str) -> pl.DataFrame:
        try:
            with duckdb.connect(self.db_path) as con:
                result = con.execute(sql).pl()
            return result
        except Exception as err:
            print(err, type(err), traceback.format_exc())
            raise