from flows.pipeline import pipeline

if __name__ == "__main__":
    # Runs every day at 06:00 UTC
    pipeline.serve(name="daily-weather", cron="0 6 * * *")
