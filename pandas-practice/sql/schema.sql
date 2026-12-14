CREATE TABLE IF NOT EXISTS bom_raw (
    year                                INTEGER NOT NULL,
    month                               INTEGER NOT NULL,
    produced_material                   INTEGER NOT NULL,
    produced_material_production_type   INTEGER NOT NULL,
    produced_material_release_type      TEXT NOT NULL,
    produced_material_quantity          NUMERIC(18, 4) NOT NULL,
    component_material                  INTEGER NOT NULL,
    component_material_production_type  INTEGER,
    component_material_release_type     TEXT NOT NULL,
    component_material_quantity         NUMERIC(18, 4) NOT NULL,
    plant_id                            TEXT NOT NULL
);