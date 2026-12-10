import pandas as pd

TEMP_RANGE = (-60, 60)
HUMIDITY_RANGE = (0, 100)


def check_missing(df, columns):
    problems = []
    for col in columns:
        n = int(df[col].isna().sum())
        if n:
            problems.append(f"{col}: {n} missing values")
    return problems


def check_duplicates(df):
    n = int(df.duplicated(subset=["location", "time"]).sum())
    return [f"{n} duplicate (location, time) rows"] if n else []


def check_range(df, col, low, high):
    bad = df[(df[col] < low) | (df[col] > high)]
    if len(bad):
        return [f"{col}: {len(bad)} values outside {low} to {high}"]
    return []


def check_coverage(df, expected_locations, hours_per_day=24):
    problems = []

    missing = set(expected_locations) - set(df["location"].unique())
    if missing:
        problems.append(f"locations with no data: {sorted(missing)}")

    counts = df.groupby(["location", "date"]).size()
    for (loc, day), n in counts[counts < hours_per_day].items():
        problems.append(f"{loc} on {day}: only {n} of {hours_per_day} hours")

    return problems


def run_all(df, expected_locations):
    problems = []
    problems += check_missing(df, ["temperature_2m", "relative_humidity_2m"])
    problems += check_duplicates(df)
    problems += check_range(df, "temperature_2m", *TEMP_RANGE)
    problems += check_range(df, "relative_humidity_2m", *HUMIDITY_RANGE)
    problems += check_coverage(df, expected_locations)
    return problems