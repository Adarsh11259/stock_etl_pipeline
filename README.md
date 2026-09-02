# Stock ETL Pipeline

An end-to-end ETL pipeline that pulls daily stock market data, transforms it with pandas, and loads it into a containerized PostgreSQL database — orchestrated on a schedule with Apache Airflow.

## What it does

1. **Extract** — pulls historical price data for multiple tickers via the `yfinance` API
2. **Transform** — cleans the data and engineers features: 7-day and 20-day moving averages, daily return percentage, and a high-volume flag
3. **Load** — writes the results into a PostgreSQL database, using **idempotent upserts** (delete-then-append by ticker + date) so the pipeline can safely be re-run or retried without creating duplicate records

The whole pipeline is orchestrated by an Airflow DAG, running the three steps as separate, independently retryable tasks on a daily schedule.

## Architecture

```
yfinance API
      |
      v
  extract.py  ──────>  transform.py  ──────>  load.py
                                                  |
                                                  v
                                    PostgreSQL (Docker container)
```

Orchestrated by Airflow (also containerized via Docker Compose), which wraps each step above into a scheduled, monitored task with automatic retry handling.

## Tech stack

- **Python** — pandas, SQLAlchemy, psycopg2
- **PostgreSQL** — containerized via Docker
- **Apache Airflow** — pipeline orchestration (TaskFlow API)
- **Docker / Docker Compose** — environment isolation and reproducibility

## Project structure

```
.
├── extract.py             # Pulls raw price data from yfinance
├── transform.py           # Cleans data, engineers features
├── load.py                # Idempotent writes to PostgreSQL
├── main.py                # Runs the pipeline manually, end-to-end
├── queries.py              # Reusable SQL query helpers
├── requirements.txt
└── airflow/
    ├── docker-compose.yaml   # Airflow services (scheduler, webserver, etc.)
    └── dags/
        └── stock_dag.py       # DAG wiring extract → transform → load
```

## Key design decisions

- **Postgres over SQLite** — a real client-server database, matching production data engineering environments rather than a local file-based store.
- **Docker for reproducibility** — the entire database and orchestration layer runs in isolated containers, with no manual local installs required.
- **Idempotent loads** — rather than blindly appending or replacing the entire table, the load step deletes only the rows that overlap with the incoming batch (matched by ticker + date) before inserting. This means retried or repeated runs never produce duplicate records.

## Running it locally

**Manual run:**
```bash
pip install -r requirements.txt
docker start stock-postgres   # or `docker run` if creating it for the first time
python main.py
```

**Via Airflow:**
```bash
cd airflow
docker compose up -d
```
Then open `http://localhost:8080`, enable the `stock_pipeline_dag`, and trigger a run.

Both paths read database credentials from a local `.env` file (not committed — see `.gitignore`).

## Possible next steps

- PySpark / Databricks for larger-scale transformations
- dbt for SQL-based transformation modeling
- Kafka for streaming ingestion
