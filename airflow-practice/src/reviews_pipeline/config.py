from pathlib import Path

FS_CONN_ID = "fs_local"
SOURCE_FILENAME = "tiktok_google_play_reviews.csv"

MONGO_CONN_ID = "mongo_reviews"
MONGO_COLLECTION = "reviews"

DATA_DIR = Path("/opt/airflow/data")
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = DATA_DIR / "reports"
