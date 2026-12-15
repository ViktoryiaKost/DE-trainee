# Airflow Reviews Pipeline

Local ETL project using Apache Airflow 3.4, Python 3.12, and MongoDB 8.

## Pipeline

- `process_reviews`: validates CSV columns, replaces missing values, sorts reviews by date, and cleans comment text.
- `load_reviews`: upserts processed reviews into `reviews_db.reviews` by review ID.
- `report_reviews`: exports frequent comments, short comments, and daily average ratings as JSON.

Airflow Assets trigger loading after processing and reporting after loading.
DAGs are in `dags/`; reusable code and settings are in `src/reviews_pipeline/`.

## First Run

Requires Docker with Docker Compose. Run commands from this directory.

1. Copy the environment template and build the image:

   ```bash
   cp .env.example .env
   docker compose build
   ```

2. Generate a Fernet key:

   ```bash
   docker run --rm --entrypoint python airflow-practice:3.4.0 \
     -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

   Set `FERNET_KEY` to this value and fill in `MONGO_INITDB_ROOT_PASSWORD` in `.env`.

3. Place `tiktok_google_play_reviews.csv` in `data/raw/`.

4. Initialize Airflow and start the services:

   ```bash
   docker compose run --rm airflow-init
   docker compose up -d
   ```

   Initialization creates or updates the `fs_local` and `mongo_reviews` connections.

5. Open the [Airflow UI](http://localhost:8080) (default login: `airflow` / `airflow`).
   Unpause all three DAGs, then manually trigger `process_reviews`.

Processed CSV files are saved in `data/processed/<run>/` and JSON reports in `data/reports/<run>/`.

## Code Checks

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/ruff check dags src
.venv/bin/ruff format --check dags src
```

Stop the services with `docker compose down`.
