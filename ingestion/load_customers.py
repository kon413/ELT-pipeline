import os
from pathlib import Path

from google.cloud import bigquery
from dotenv import load_dotenv


load_dotenv()

project_id = os.getenv("GCP_PROJECT_ID")
dataset_name = os.getenv("BQ_DATASET", "stripe_raw")

if not project_id:
    raise RuntimeError("GCP_PROJECT_ID is missing")


def load_customers():
    """Load customers.jsonl into a BigQuery raw table."""
    project_root = Path(__file__).resolve().parent.parent
    source_file = project_root / "data" / "landing" / "customers.jsonl"

    if not source_file.exists():
        raise FileNotFoundError("customers.jsonl was not found")

    client = bigquery.Client(project=project_id)
    table_id = f"{project_id}.{dataset_name}.customers_raw"

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
        autodetect=True,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )

    with source_file.open("rb") as file:
        load_job = client.load_table_from_file(
            file,
            table_id,
            job_config=job_config,
        )
        load_job.result()

    table = client.get_table(table_id)
    print(f"Loaded {table.num_rows} rows into {table_id}")


if __name__ == "__main__":
    load_customers()
