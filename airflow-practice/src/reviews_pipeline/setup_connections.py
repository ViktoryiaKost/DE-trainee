import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from reviews_pipeline.config import FS_CONN_ID, MONGO_CONN_ID, RAW_DIR


def main():
    username = os.environ["MONGO_INITDB_ROOT_USERNAME"]
    password = os.environ["MONGO_INITDB_ROOT_PASSWORD"]

    if not username or not password:
        raise ValueError("MongoDB username and password must not be empty")

    connections = {
        FS_CONN_ID: {
            "conn_type": "fs",
            "extra": json.dumps(
                {
                    "path": str(RAW_DIR),
                }
            ),
        },
        MONGO_CONN_ID: {
            "conn_type": "mongo",
            "host": "mongodb",
            "port": 27017,
            "login": username,
            "password": password,
            "schema": "reviews_db",
            "extra": json.dumps(
                {
                    "authSource": "admin",
                    "ssl": False,
                }
            ),
        },
    }

    with TemporaryDirectory() as temporary_dir:
        connection_file = Path(temporary_dir) / "connections.json"
        connection_file.write_text(
            json.dumps(connections),
            encoding="utf-8",
        )

        subprocess.run(
            [
                "airflow",
                "connections",
                "import",
                "--overwrite",
                str(connection_file),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
