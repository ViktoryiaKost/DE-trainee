from pathlib import Path

from airflow.providers.standard.hooks.filesystem import FSHook
from airflow.providers.standard.sensors.filesystem import FileSensor
from airflow.sdk import dag, get_current_context, task, task_group
from pendulum import datetime

from reviews_pipeline.assets import PROCESSED_REVIEWS
from reviews_pipeline.config import FS_CONN_ID, PROCESSED_DIR, SOURCE_FILENAME


def get_source_path():
    folder = FSHook(fs_conn_id=FS_CONN_ID).get_path()
    return Path(folder) / SOURCE_FILENAME


@dag(
    dag_id="process_reviews",
    start_date=datetime(2026, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["reviews"],
)
def process_reviews():
    wait_for_file = FileSensor(
        task_id="wait_for_file",
        fs_conn_id=FS_CONN_ID,
        filepath=SOURCE_FILENAME,
        poke_interval=10,
        timeout=600,
        mode="reschedule",
    )

    @task.branch
    def check_file():
        import pandas as pd

        file_path = get_source_path()

        try:
            df = pd.read_csv(
                file_path,
                nrows=1,
                encoding="utf-8-sig",
            )
        except pd.errors.EmptyDataError:
            return "log_empty_file"

        if df.empty:
            return "log_empty_file"

        return "transform_reviews.replace_nulls"

    @task.bash
    def log_empty_file():
        return 'echo "Input CSV is empty: no data rows found"'

    @task_group(group_id="transform_reviews")
    def transform_reviews():

        @task
        def replace_nulls():
            import pandas as pd

            from reviews_pipeline.transformations import replace_missing_values
            from reviews_pipeline.validation import validate_source_columns

            source = get_source_path()

            df = pd.read_csv(
                source,
                dtype="string",
                encoding="utf-8-sig",
            )
            validate_source_columns(df.columns)
            df, missing_count = replace_missing_values(df)

            run_id = get_current_context()["run_id"]
            folder_name = run_id.replace(":", "_").replace("/", "_")

            output_dir = PROCESSED_DIR / folder_name
            output_dir.mkdir(parents=True, exist_ok=True)

            output_path = output_dir / "01_nulls_replaced.csv"
            df.to_csv(output_path, index=False, encoding="utf-8")

            print(f"Rows: {len(df)}")
            print(f"Replaced missing values: {missing_count}")
            print(f"Saved to: {output_path}")

            return str(output_path)

        @task
        def sort_by_date(input_path):
            import pandas as pd

            from reviews_pipeline.transformations import sort_reviews_by_date

            df = pd.read_csv(
                input_path,
                dtype="string",
                keep_default_na=False,
            )

            df, date_values = sort_reviews_by_date(df)

            missing_dates = int(date_values.isna().sum())
            valid_dates = date_values.dropna()

            first_date = valid_dates.iloc[0] if not valid_dates.empty else "-"
            last_date = valid_dates.iloc[-1] if not valid_dates.empty else "-"

            output_path = Path(input_path).with_name("02_sorted.csv")
            df.to_csv(output_path, index=False, encoding="utf-8")

            print(f"Rows: {len(df)}")
            print(f"Rows with missing date: {missing_dates}")
            print(f"First date: {first_date}")
            print(f"Last date: {last_date}")
            print(f"Saved to: {output_path}")

            return str(output_path)

        @task(outlets=[PROCESSED_REVIEWS])
        def clean_content(input_path):
            import pandas as pd

            from reviews_pipeline.transformations import clean_content_column

            df = pd.read_csv(
                input_path,
                dtype="string",
                keep_default_na=False,
            )

            df, changed_count = clean_content_column(df)

            output_path = Path(input_path).with_name("03_cleaned.csv")
            df.to_csv(output_path, index=False, encoding="utf-8")

            print(f"Rows: {len(df)}")
            print(f"Changed comments: {changed_count}")
            print(f"Saved to: {output_path}")

            outlet_events = get_current_context()["outlet_events"]

            outlet_events[PROCESSED_REVIEWS].extra = {
                "file_path": str(output_path),
                "row_count": len(df),
            }

            return str(output_path)

        nulls_path = replace_nulls()
        sorted_path = sort_by_date(nulls_path)
        clean_content(sorted_path)

    branch = check_file()
    empty_task = log_empty_file()
    processing = transform_reviews()

    wait_for_file >> branch
    branch >> [empty_task, processing]


process_reviews()
