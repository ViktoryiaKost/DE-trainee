# Student Accommodation Reports

Python runs locally in `.venv`; PostgreSQL 16 runs in Docker.

## Run

Requires Python 3.9+ and Docker Compose. From `python-practice`, with Docker running:

Create `.env` with `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./run.sh --format json
```

Next launches: `./run.sh`. Use `--format xml` for XML.
Menu: `1` load data, `2–5` reports, `0` exit. Results: `output/`.

Select `1` to enter paths to the rooms and students JSON files interactively.
Missing files prompt you to try again. Press Ctrl+C to exit.
You can choose different files each time you select `1`.
Reports (`2–5`) use the data already in PostgreSQL and do not require input files.

Alternatively, pass either or both paths as arguments to skip their prompts:

```bash
./run.sh --rooms /path/to/rooms.json --students /path/to/students.json --format xml
```

Paths may be absolute, relative to the directory you launch from, or start with `~`.
Quote paths containing spaces. Invalid file arguments produce a CLI error.

The loader maps the input JSON field `room` to `students.room_id`.
On startup, `run.sh` also renames an existing `students.room` column to `room_id`,
preserving its data.

## Index

`sql/indexes.sql` is applied automatically by `run.sh`:

```sql
CREATE INDEX IF NOT EXISTS idx_students_room
    ON students (room_id);
```

The index targets `students.room_id`, the join key used by the reports.
Alternatives to evaluate separately include `(room_id, birthday)`, `(room_id, sex)`,
and a covering index with the report columns.

Recorded local measurements:

| Metric | Before | After |
| --- | --- | --- |
| Planning buffers | `shared hit=60 dirtied=1` | `shared hit=29 read=4` |
| Planning time | 0.906 ms | 0.346 ms |
| Execution time | 6.000 ms | 2.143 ms |

These measurements describe one local comparison. Evaluate each report with
`EXPLAIN (ANALYZE, BUFFERS)` and repeated runs; index benefits depend on the query
and data.
