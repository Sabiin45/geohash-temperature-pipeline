import sys

import pandas as pd
from prefect import flow, task

from ingest.weather import LOCATIONS, fetch_all, save_catalog
from validate.checks import run_all


@task(retries=3, retry_delay_seconds=10)
def fetch_task(start_date=None, end_date=None):
    return fetch_all(start_date, end_date)


@task
def save_task(df):
    save_catalog(df)


@task
def validate_task(expected_locations):
    df = pd.read_parquet("data/catalog")
    df["date"] = df["date"].astype(str)

    problems = run_all(df, expected_locations)
    if problems:
        raise ValueError("Validation failed: " + "; ".join(problems))
    return len(df)


@flow(name="geohash-temperature-pipeline", log_prints=True)
def pipeline(start_date=None, end_date=None):
    df = fetch_task(start_date, end_date)
    save_task(df)
    rows = validate_task(list(LOCATIONS.keys()))
    print(f"Pipeline finished. {rows} rows in catalog passed validation.")


@flow(name="backfill", log_prints=True)
def backfill(start_date, end_date):
    days = pd.date_range(start_date, end_date).strftime("%Y-%m-%d")
    for day in days:
        print(f"Backfilling {day}")
        pipeline(start_date=day, end_date=day)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "backfill":
        backfill(sys.argv[2], sys.argv[3])
    else:
        pipeline()
