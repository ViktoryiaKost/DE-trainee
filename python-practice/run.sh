#!/bin/sh
set -eu

project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

docker compose --project-directory "$project_dir" up -d --wait db

docker compose --project-directory "$project_dir" exec -T db sh -c \
  'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
  < "$project_dir/sql/schema.sql"

docker compose --project-directory "$project_dir" exec -T db sh -c \
  'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
  < "$project_dir/sql/indexes.sql"

. "$project_dir/.env"

export DB_HOST=127.0.0.1
export DB_PORT=5432
export DB_NAME="$POSTGRES_DB"
export DB_USER="$POSTGRES_USER"
export DB_PASSWORD="$POSTGRES_PASSWORD"
export PYTHONPATH="$project_dir${PYTHONPATH:+:$PYTHONPATH}"

exec "$project_dir/.venv/bin/python" -m src.cli "$@"
