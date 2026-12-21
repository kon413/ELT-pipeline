# Stripe Customer ELT Pipeline

A local ELT portfolio project that extracts Stripe Sandbox customers, loads raw JSONL data into Google BigQuery, transforms it with dbt, and schedules the workflow with Apache Airflow.

## Architecture

```text
Stripe API
    │
    ▼
Python extraction
    │  customers.jsonl
    ▼
BigQuery: stripe_raw.customers_raw
    │
    ▼
dbt staging model
    │  stg_customers
    ▼
dbt analytics mart
    │  dim_customers
    ▼
BigQuery: stripe_analytics.dim_customers
```

Apache Airflow runs the pipeline in this order:

```text
extract_stripe_customers
        ↓
load_customers_to_bigquery
        ↓
run_dbt_transformations
```

## Tech Stack

- Python 3.12
- Stripe API Sandbox
- Google Cloud BigQuery
- dbt Core and dbt-BigQuery
- Apache Airflow 3
- Local Executor
- Google Cloud Application Default Credentials

## Pipeline Components

### Extraction

`ingestion/extract_customers.py` downloads customer records from Stripe test mode and writes newline-delimited JSON to:

```text
data/landing/customers.jsonl
```

### Loading

`ingestion/load_customers.py` loads the JSONL file into:

```text
<GCP_PROJECT_ID>.stripe_raw.customers_raw
```

The table uses `WRITE_TRUNCATE`, so each run replaces the raw table with the latest extract.

### Transformation

dbt builds:

- `stripe_analytics.stg_customers` — a staging view that normalizes raw customer fields
- `stripe_analytics.dim_customers` — an analytics table with readable customer names

### Orchestration

`dags/stripe_customer_elt.py` defines the Airflow DAG and task dependencies. The current schedule is every two minutes.

## Local Setup

### 1. Create and activate a virtual environment

```bash
cd /Users/kon/stripe-data-pipeline
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Add a Stripe test secret key to `.env`:

```dotenv
STRIPE_API_KEY=your_stripe_test_secret_key
GCP_PROJECT_ID=your-gcp-project-id
BQ_DATASET=stripe_raw
BQ_DBT_DATASET=stripe_analytics
BQ_LOCATION=US
```

Never commit `.env` or production credentials.

### 3. Authenticate with Google Cloud

```bash
gcloud auth application-default login
gcloud auth login
gcloud config set project YOUR_GCP_PROJECT_ID
```

Enable the BigQuery API and create the required datasets:

```bash
bq mk --location=US YOUR_GCP_PROJECT_ID:stripe_raw
bq mk --location=US YOUR_GCP_PROJECT_ID:stripe_analytics
```

## Run Manually

### Extract

```bash
.venv/bin/python ingestion/extract_customers.py
```

### Load

```bash
.venv/bin/python ingestion/load_customers.py
```

### Transform

```bash
cd transformations
../.venv/bin/dbt run --profiles-dir .
cd ..
```

## Run with Airflow

From the project root:

```bash
source .venv/bin/activate
export AIRFLOW_HOME=/Users/kon/stripe-data-pipeline
export AIRFLOW__CORE__DAGS_FOLDER=/Users/kon/stripe-data-pipeline/dags
export AIRFLOW__API_AUTH__JWT_ISSUER=http://localhost:8080
airflow standalone
```

Open:

```text
http://localhost:8080
```

Pause the DAG before presentation, then trigger one manual run for a clean demonstration.

## BigQuery Validation

```sql
SELECT COUNT(*) AS raw_customer_count
FROM `YOUR_GCP_PROJECT_ID.stripe_raw.customers_raw`;

SELECT COUNT(*) AS analytics_customer_count
FROM `YOUR_GCP_PROJECT_ID.stripe_analytics.dim_customers`;

SELECT *
FROM `YOUR_GCP_PROJECT_ID.stripe_analytics.dim_customers`
LIMIT 20;
```

## Repository Structure

```text
.
├── dags/
│   └── stripe_customer_elt.py
├── data/landing/
│   └── customers.jsonl
├── ingestion/
│   ├── extract_customers.py
│   └── load_customers.py
├── transformations/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── models/
├── .env.example
├── .gitignore
└── requirements.txt
```

## Security Notes

- Use Stripe test-mode keys only.
- Keep `.env`, Airflow database files, generated passwords, service-account keys, logs, and virtual environments outside source control.
- Rotate any key that has previously been shared or committed.
- Use Google Cloud Application Default Credentials for local development.
