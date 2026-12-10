# Geohash Temperature Data Pipeline

A small, automated data pipeline that collects hourly weather data, assigns each location to a geohash cell, stores a partitioned Parquet catalog, validates it, and runs on a schedule with Prefect.

Built as a focused prototype to practise the core of a data engineering workflow: ingestion, geospatial indexing, partitioned storage, orchestration and data quality checks.

## What it does

1. **Ingest:** fetches hourly temperature and humidity from the Open-Meteo API for five Kathmandu Valley locations.
2. **Geohash:** assigns every location to a geohash cell (precision 6, about 1 km).
3. **Store:** writes a catalog as Parquet, partitioned by date.
4. **Query:** reads the catalog with DuckDB SQL.
5. **Validate:** checks every run for missing values, duplicate records, out-of-range values and coverage gaps.
6. **Orchestrate:** a Prefect flow with task retries, a date-range backfill and a daily schedule.

## Architecture

```
Open-Meteo API
      |
      v
 fetch_task (retries=3)
      |
      v
 save_task  -->  data/catalog/date=YYYY-MM-DD/*.parquet
      |
      v
 validate_task  -->  fails the run if any check fails
```

## Project structure

```
ingest/weather.py      fetch, geohash and write the catalog
validate/checks.py     validation functions
flows/pipeline.py      Prefect flow and backfill
flows/serve.py         daily schedule (06:00 UTC)
run_validation.py      run the checks on the current catalog
query_catalog.py       example DuckDB query
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install requests pandas pyarrow pygeohash duckdb prefect
```

## Usage

Run the pipeline once (last 3 days):

```bash
python -m flows.pipeline
```

Backfill a date range (one run per day):

```bash
python -m flows.pipeline backfill 2026-11-20 2026-11-25
```

Query the catalog:

```bash
python query_catalog.py
```

Run the validation checks on their own:

```bash
python run_validation.py
```

Run on a schedule (needs a Prefect server in another terminal):

```bash
prefect server start
prefect config set PREFECT_API_URL=http://127.0.0.1:4200/api
python -m flows.serve
```

## Data quality checks

- Missing values in temperature and humidity
- Duplicate (location, time) records
- Temperature outside -60 to 60 °C and humidity outside 0 to 100 %
- Coverage: every location present and 24 hours per day

The checks were tested by deliberately tightening a range and confirming that the run failed.

## Design decisions

- **Idempotent writes:** a rerun replaces only the date partitions it loads, so rerunning or backfilling a day never creates duplicates.
- **One run per day in a backfill:** a single failed day does not stop the others and can be rerun alone.
- **Retries on the API call:** a temporary network failure is retried 3 times before the run fails.

## Limitations

- Uses Open-Meteo's regular endpoint, which covers recent dates only. Older dates would need its archive API.
- The schedule runs only while the serve process and the machine are running. A production setup would use a hosted Prefect or a server.
- Storage is local. Cloud object storage (S3) is not added yet.

## Possible next steps

- Add building density from OpenStreetMap per geohash cell
- Store the catalog on AWS S3
- Compare feature schemas between training and inference datasets