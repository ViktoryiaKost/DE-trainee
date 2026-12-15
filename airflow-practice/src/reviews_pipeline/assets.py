from airflow.sdk import Asset

PROCESSED_REVIEWS = Asset("processed_reviews")
LOADED_REVIEWS = Asset("loaded_reviews")
