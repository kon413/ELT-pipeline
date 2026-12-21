from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator


PROJECT_ROOT = "/Users/kon/stripe-data-pipeline"
PYTHON = f"{PROJECT_ROOT}/.venv/bin/python"

with DAG(
    dag_id="stripe_customer_elt",
    description="Extract Stripe customers, load BigQuery, and run dbt",
    start_date=datetime(2026, 1, 1),
    schedule="*/2 * * * *",
    catchup=False,
    default_args={
        "retries": 1,
        "retry_delay": timedelta(minutes=2),
    },
) as dag:
    extract = BashOperator(
        task_id="extract_stripe_customers",
        bash_command=f"cd {PROJECT_ROOT} && {PYTHON} ingestion/extract_customers.py",
    )

    load = BashOperator(
        task_id="load_customers_to_bigquery",
        bash_command=f"cd {PROJECT_ROOT} && {PYTHON} ingestion/load_customers.py",
    )

    transform = BashOperator(
        task_id="run_dbt_transformations",
        bash_command=(
            f"cd {PROJECT_ROOT}/transformations && "
            f"{PROJECT_ROOT}/.venv/bin/dbt run --profiles-dir ."
        ),
    )

    extract >> load >> transform
