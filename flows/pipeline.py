import pandas as pd
from prefect import flow, task

from ingest.weather import LOCATIONS, fetch_all, save_catalog
from validate.checks import run_all


@task(retries=3, retry_delay_seconds=10)
def fetch_task():
    return fetch_all()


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
def pipeline():
    df = fetch_task()
    save_task(df)
    rows = validate_task(list(LOCATIONS.keys()))
    print(f"Pipeline finished. {rows} rows passed validation.")


if __name__ == "__main__":
    pipeline()