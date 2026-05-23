# =============================================================================
# dag_finbank.py
#
# DAG de orquestração do pipeline FinBank no Apache Airflow.
#
# Utiliza PapermillOperator para executar os notebooks de ingestão em sequência,
# garantindo independência entre as tasks e rastreabilidade via notebook de saída.
#
# Em caso de falha, o callback failure_email notifica via SendEmail.
#
# Ordem de execução:
#   ingest_clientes → ingest_transacoes → ingest_cartao
#
# Autor: Bruna Santos
# =============================================================================

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.papermill_operator import PapermillOperator
from airflow.utils.dates import days_ago
import sys
import os

sys.path.append(os.path.join(os.environ.get('AIRFLOW_HOME', ''), 'custom_class'))
from SendEmail import failure_email

default_args = {
    "owner": "bruna.santos",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="dag_finbank_ingestao",
    default_args=default_args,
    description="Pipeline de ingestão FinBank — clientes, transacoes e cartao",
    start_date=datetime(2025, 1, 1),
    schedule_interval="@daily",
    catchup=False,
    tags=["finbank", "ingestao", "analytics"],
) as dag:

    ingest_clientes = PapermillOperator(
        task_id="ingest_clientes",
        on_failure_callback=failure_email,
        input_nb="ingestion/01_ingest_clientes.ipynb",
        output_nb=f"ingestion/hist/01_ingest_clientes_{datetime.today().strftime('%Y%m%d_%H%M%S')}.ipynb",
        kernel_name="python3",
    )

    ingest_transacoes = PapermillOperator(
        task_id="ingest_transacoes",
        on_failure_callback=failure_email,
        input_nb="ingestion/02_ingest_transacoes.ipynb",
        output_nb=f"ingestion/hist/02_ingest_transacoes_{datetime.today().strftime('%Y%m%d_%H%M%S')}.ipynb",
        kernel_name="python3",
    )

    ingest_cartao = PapermillOperator(
        task_id="ingest_cartao",
        on_failure_callback=failure_email,
        input_nb="ingestion/03_ingest_cartao.ipynb",
        output_nb=f"ingestion/hist/03_ingest_cartao_{datetime.today().strftime('%Y%m%d_%H%M%S')}.ipynb",
        kernel_name="python3",
    )

    ingest_clientes >> ingest_transacoes >> ingest_cartao