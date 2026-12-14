CREATE OR REPLACE VIEW bom_explosion AS
WITH RECURSIVE
monthly_prod AS (
    SELECT DISTINCT
        plant_id,
        year,
        month,
        produced_material,
        produced_material_release_type,
        produced_material_production_type,
        produced_material_quantity
    FROM bom_raw
),
annual_prod AS (
    SELECT
        plant_id,
        year,
        produced_material,
        produced_material_release_type,
        produced_material_production_type,
        SUM(produced_material_quantity) AS produced_material_quantity
    FROM monthly_prod
    GROUP BY
        plant_id,
        year,
        produced_material,
        produced_material_release_type,
        produced_material_production_type
),
annual_comp AS (
    SELECT
        plant_id,
        year,
        produced_material,
        component_material,
        component_material_release_type,
        component_material_production_type,
        SUM(component_material_quantity) AS component_material_quantity
    FROM bom_raw
    GROUP BY
        plant_id,
        year,
        produced_material,
        component_material,
        component_material_release_type,
        component_material_production_type
),
annual_bom AS (
    SELECT
        c.plant_id,
        c.year,
        c.produced_material,
        p.produced_material_release_type,
        p.produced_material_production_type,
        p.produced_material_quantity,
        c.component_material,
        c.component_material_release_type,
        c.component_material_production_type,
        c.component_material_quantity
    FROM annual_comp c
    JOIN annual_prod p
      ON p.plant_id = c.plant_id
     AND p.year = c.year
     AND p.produced_material = c.produced_material
),
bom_tree AS (
    SELECT
        f.plant_id AS plant,
        f.produced_material AS fin_material_id,
        f.produced_material_release_type AS fin_material_release_type,
        f.produced_material_production_type AS fin_material_production_type,
        f.produced_material_quantity AS fin_production_quantity,
        p.produced_material AS prod_material_id,
        p.produced_material_release_type AS prod_material_release_type,
        p.produced_material_production_type AS prod_material_production_type,
        p.produced_material_quantity AS prod_material_production_quantity,
        p.component_material AS component_id,
        p.component_material_release_type,
        p.component_material_production_type,
        p.component_material_quantity AS component_consumption_quantity,
        f.year,
        1 AS depth
    FROM annual_bom f
    JOIN annual_bom p
      ON p.plant_id = f.plant_id
     AND p.year = f.year
     AND p.produced_material = f.component_material
     AND p.produced_material_release_type = 'PROD'
    WHERE f.produced_material_release_type = 'FIN'

    UNION ALL

    SELECT
        t.plant,
        t.fin_material_id,
        t.fin_material_release_type,
        t.fin_material_production_type,
        t.fin_production_quantity,
        p.produced_material AS prod_material_id,
        p.produced_material_release_type AS prod_material_release_type,
        p.produced_material_production_type AS prod_material_production_type,
        p.produced_material_quantity AS prod_material_production_quantity,
        p.component_material AS component_id,
        p.component_material_release_type,
        p.component_material_production_type,
        p.component_material_quantity AS component_consumption_quantity,
        t.year,
        t.depth + 1 AS depth
    FROM bom_tree t
    JOIN annual_bom p
      ON p.plant_id = t.plant
     AND p.year = t.year
     AND p.produced_material = t.component_id
     AND p.produced_material_release_type = 'PROD'
    WHERE t.component_material_release_type = 'PROD'
      AND t.depth < 20
)
SELECT
    plant,
    fin_material_id,
    fin_material_release_type,
    fin_material_production_type,
    ROUND(fin_production_quantity, 2) AS fin_production_quantity,
    prod_material_id,
    prod_material_release_type,
    prod_material_production_type,
    ROUND(prod_material_production_quantity, 2) AS prod_material_production_quantity,
    component_id,
    component_material_release_type,
    component_material_production_type,
    ROUND(component_consumption_quantity, 2) AS component_consumption_quantity,
    year
FROM bom_tree
ORDER BY plant, year, fin_material_id, depth, prod_material_id, component_id;