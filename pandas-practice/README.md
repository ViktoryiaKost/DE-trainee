# Pandas Practice

## Contents

- `pandas_exercises.ipynb` — 1994 Census Income analysis (`data/adult.data.csv`)
- `bom_explosion.ipynb` — annual BoM hierarchy explosion in Pandas (`data/task_2_data_ex.xlsx`)
- `sql/schema.sql`, `load_to_postgres.py`, `sql/bom_explosion_view.sql` — PostgreSQL implementation (`bom_explosion` view)

## Setup

Requires Python 3.9+ and Docker Compose. From `pandas-practice`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m ipykernel install --sys-prefix --name pandas-practice --display-name "Python (pandas-practice)"
```

## Run Notebooks

```bash
source .venv/bin/activate
jupyter lab
```

Select the **`Python (pandas-practice)`** kernel (or `pandas-practice/.venv`).

## Run SQL (PostgreSQL in Docker)

Create `.env` from `.env.example`, then from `pandas-practice`:

```bash
docker compose up -d --wait db
docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < sql/schema.sql
.venv/bin/python load_to_postgres.py
docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < sql/bom_explosion_view.sql
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT * FROM bom_explosion LIMIT 10;"'
```
