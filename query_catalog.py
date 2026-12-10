import duckdb

# Average, min and max temperature per day and geohash cell
result = duckdb.sql("""
    SELECT
        date,
        geohash,
        round(avg(temperature_2m), 1) AS avg_temp,
        min(temperature_2m) AS min_temp,
        max(temperature_2m) AS max_temp,
        count(*) AS hours
    FROM read_parquet('data/catalog/*/*.parquet', hive_partitioning = true)
    GROUP BY date, geohash
    ORDER BY date, geohash
""").df()

print(result)