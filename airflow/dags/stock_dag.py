import sys
sys.path.insert(0, "/opt/airflow/stock_pipeline")

import pendulum
from airflow.sdk import dag, task

from extract import extract as extract_fn
from transform import transform as transform_fn
from load import load as load_fn


@dag(
    schedule="@daily",
    start_date=pendulum.datetime(2026, 8, 1, tz="UTC"),
    catchup=False,
    tags=["stock_pipeline"],
)
def stock_pipeline_dag():

    @task()
    def extract_task():
        return extract_fn()

    @task()
    def transform_task(raw_data):
        return transform_fn(raw_data)

    @task()
    def load_task(clean_data):
        load_fn(clean_data)

    raw = extract_task()
    clean = transform_task(raw)
    load_task(clean)


stock_pipeline_dag()