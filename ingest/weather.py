import shutil
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import pygeohash as pgh
import requests

LOCATIONS = {
    "kathmandu": (27.7172, 85.3240),
    "patan": (27.6644, 85.3188),
    "bhaktapur": (27.6710, 85.4298),
    "kirtipur": (27.6785, 85.2770),
    "thimi": (27.6805, 85.3871),
}


def fetch_location(name, lat, lon, start_date, end_date):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m",
        "start_date": start_date,
        "end_date": end_date,
        "timezone": "UTC",
    }
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    df = pd.DataFrame(response.json()["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    df["location"] = name
    df["lat"] = lat
    df["lon"] = lon
    df["geohash"] = pgh.encode(lat, lon, precision=6)
    return df


def fetch_all(start_date=None, end_date=None):
    # Default: the last 3 days, ending today
    end_date = end_date or str(date.today())
    start_date = start_date or str(date.today() - timedelta(days=2))

    frames = [
        fetch_location(n, lat, lon, start_date, end_date)
        for n, (lat, lon) in LOCATIONS.items()
    ]
    return pd.concat(frames, ignore_index=True)


def save_catalog(df, path="data/catalog"):
    df = df.copy()
    df["date"] = df["time"].dt.date.astype(str)

    # Replace only the dates present in this batch, so other days are untouched
    for day in df["date"].unique():
        partition = Path(path) / f"date={day}"
        if partition.exists():
            shutil.rmtree(partition)

    df.to_parquet(path, partition_cols=["date"], index=False)


if __name__ == "__main__":
    df = fetch_all()
    save_catalog(df)
    print(f"Saved {len(df)} rows")
