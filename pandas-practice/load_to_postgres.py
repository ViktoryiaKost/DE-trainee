from pathlib import Path
import pandas as pd
import psycopg


def load_env(path: Path) -> dict[str, str]:
    env = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip()
    return env


def load_excel_to_postgres(excel_path: Path, env_path: Path) -> None:
    env = load_env(env_path)
    df = pd.read_excel(excel_path)
    df.columns = df.columns.str.strip().str.lower()

    rows = [
        (
            int(r.year),
            int(r.month),
            int(r.produced_material),
            int(r.produced_material_production_type),
            str(r.produced_material_release_type),
            round(float(r.produced_material_quantity), 4),
            int(r.component_material),
            int(r.component_material_production_type)
            if pd.notna(r.component_material_production_type)
            else None,
            str(r.component_material_release_type),
            round(float(r.component_material_quantity), 4),
            str(r.plant_id),
        )
        for r in df.itertuples(index=False)
    ]

    insert_sql = """
        INSERT INTO bom_raw (
            year,
            month,
            produced_material,
            produced_material_production_type,
            produced_material_release_type,
            produced_material_quantity,
            component_material,
            component_material_production_type,
            component_material_release_type,
            component_material_quantity,
            plant_id
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname=env["POSTGRES_DB"],
        user=env["POSTGRES_USER"],
        password=env["POSTGRES_PASSWORD"],
    ) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE bom_raw")
            cur.executemany(insert_sql, rows)
            count = cur.execute("SELECT COUNT(*) FROM bom_raw").fetchone()[0]

    print(f"Loaded {count} rows into bom_raw")


if __name__ == "__main__":
    base_dir = Path(__file__).parent
    load_excel_to_postgres(
        excel_path=base_dir / "data" / "task_2_data_ex.xlsx",
        env_path=base_dir / ".env",
    )