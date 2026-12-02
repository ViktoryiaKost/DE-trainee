from pathlib import Path

from airflow.sdk import dag, get_current_context, task
from pendulum import datetime

from reviews_pipeline.assets import LOADED_REVIEWS, PROCESSED_REVIEWS
from reviews_pipeline.config import MONGO_COLLECTION, MONGO_CONN_ID


@dag(
    dag_id="load_reviews",
    start_date=datetime(2026, 1, 1, tz="UTC"),
    schedule=[PROCESSED_REVIEWS],
    catchup=False,
    max_active_runs=1,
    tags=["reviews", "mongodb"],
)
def load_reviews():

    @task
    def get_processed_files():
        context = get_current_context()
        events_by_asset = context.get("triggering_asset_events") or {}

        paths = []

        for events in events_by_asset.values():
            for event in events:
                file_path = event.extra.get("file_path")

                if not file_path:
                    raise ValueError("Asset event has no file_path")

                if not Path(file_path).is_file():
                    raise FileNotFoundError(file_path)

                if file_path not in paths:
                    paths.append(file_path)

                print(f"File: {file_path}")
                print(f"Rows announced: {event.extra.get('row_count')}")

        if not paths:
            raise ValueError("Run this DAG through a processed_reviews Asset event")

        return paths

    @task(outlets=[LOADED_REVIEWS])
    def load_into_mongodb(file_paths):
        import pandas as pd
        from airflow.providers.mongo.hooks.mongo import MongoHook
        from pymongo import ReplaceOne

        from reviews_pipeline.mongo_io import prepare_document

        total_rows = 0
        inserted = 0
        matched = 0

        with MongoHook(mongo_conn_id=MONGO_CONN_ID) as hook:
            collection = hook.get_collection(
                mongo_collection=MONGO_COLLECTION,
            )

            for file_path in file_paths:
                chunks = pd.read_csv(
                    file_path,
                    dtype="string",
                    keep_default_na=False,
                    chunksize=5000,
                )

                for chunk in chunks:
                    operations = []

                    for record in chunk.to_dict("records"):
                        document = prepare_document(record)

                        operations.append(
                            ReplaceOne(
                                {"_id": document["_id"]},
                                document,
                                upsert=True,
                            )
                        )

                    result = collection.bulk_write(
                        operations,
                        ordered=False,
                    )

                    total_rows += len(chunk)
                    inserted += result.upserted_count
                    matched += result.matched_count

                print(f"Processed file: {file_path}")

            print(f"Processed rows: {total_rows}")
            print(f"Inserted documents: {inserted}")
            print(f"Matched existing documents: {matched}")
            print(f"Collection documents: {collection.count_documents({})}")

        return total_rows

    file_paths = get_processed_files()
    load_into_mongodb(file_paths)


load_reviews()
