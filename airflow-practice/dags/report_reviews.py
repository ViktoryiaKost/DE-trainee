from airflow.sdk import dag, get_current_context, task
from pendulum import datetime

from reviews_pipeline.assets import LOADED_REVIEWS
from reviews_pipeline.config import MONGO_COLLECTION, MONGO_CONN_ID, REPORTS_DIR


@dag(
    dag_id="report_reviews",
    start_date=datetime(2026, 1, 1, tz="UTC"),
    schedule=[LOADED_REVIEWS],
    catchup=False,
    max_active_runs=1,
    tags=["reviews", "mongodb", "reports"],
)
def report_reviews():

    @task
    def check_collection():
        from airflow.providers.mongo.hooks.mongo import MongoHook

        with MongoHook(mongo_conn_id=MONGO_CONN_ID) as hook:
            collection = hook.get_collection(mongo_collection=MONGO_COLLECTION)
            count = collection.count_documents({})

        if count == 0:
            raise ValueError("The reviews collection is empty")

        print(f"Collection documents: {count}")
        return count

    @task
    def generate_reports():
        from airflow.providers.mongo.hooks.mongo import MongoHook
        from bson.json_util import dumps

        from reviews_pipeline.mongo_queries import REPORT_QUERIES

        run_id = get_current_context()["run_id"]
        folder_name = run_id.replace(":", "_").replace("/", "_")

        output_dir = REPORTS_DIR / folder_name
        output_dir.mkdir(parents=True, exist_ok=True)

        with MongoHook(mongo_conn_id=MONGO_CONN_ID) as hook:
            collection = hook.get_collection(mongo_collection=MONGO_COLLECTION)

            for filename, pipeline in REPORT_QUERIES.items():
                output_path = output_dir / filename
                temporary_path = output_path.with_suffix(".json.tmp")
                count = 0

                with (
                    collection.aggregate(
                        pipeline,
                        allowDiskUse=True,
                    ) as cursor,
                    temporary_path.open("w", encoding="utf-8") as report,
                ):
                    report.write("[\n")

                    for document in cursor:
                        if count:
                            report.write(",\n")

                        report.write(
                            dumps(
                                document,
                                ensure_ascii=False,
                                indent=2,
                            )
                        )
                        count += 1

                    report.write("\n]\n")

                temporary_path.replace(output_path)

                print(f"{filename}: {count} records")

        print(f"Reports directory: {output_dir}")
        return str(output_dir)

    checked = check_collection()
    reports = generate_reports()

    checked >> reports


report_reviews()
