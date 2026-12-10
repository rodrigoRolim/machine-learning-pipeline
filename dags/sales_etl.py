from datetime import datetime

import pendulum

from airflow import DAG
from airflow.operators.bash import BashOperator

# Defines the workflow
with DAG(
    dag_id="sales_etl_pipeline",
    description="Sales data quality and ingestion pipeline",
    start_date=pendulum.datetime(
        2025, 1, 1, tz="UTC"
    ),
    schedule=None, # Means we will trigger this workflow manually for now.
    catchup=False,
    tags=["sales", "etl", "data-engineering"],
) as dag:
    # Executes a shell command. We're using it to execute our existing Python scripts without rewriting them.
    validate_data = BashOperator(
        task_id="validate_data",
        bash_command=(
            "python pipelines/validation/quality_checks.py"
        ),
        cwd="/opt/airflow/project",
    )
    load_data = BashOperator(
        task_id="load_data",
        bash_command=(
            "python pipelines/ingestion/load_to_postgres.py"
        ),
        cwd="/opt/airflow/project",
    )

    # It establishes a dependency: load_data only runs after validate_data succeeds.
    validate_data >> load_data
