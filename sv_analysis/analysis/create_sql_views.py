from sv_analysis.shared import sql_utils

# The following views are used in fish analysis.
# They need to be created in the following order:
#   1. Create analysis.fish_conditions_combinations
#   2. Create analysis.fish_spawn_chances_input
# They need to be created before fish analysis

def run_fish_analysis_create_views():
    fish_conditions_combinations_query = """
        CREATE OR REPLACE VIEW analysis.fish_conditions_combinations AS

        SELECT
            fsl."location",
            a.fish_area_type,
            fsl.season,
            w.weather,
            h.hour

        FROM (
            SELECT DISTINCT
                "location",
                fish_area_type,
                season
            FROM clean.fish_season_location
            WHERE "location" IS NOT NULL) fsl

        CROSS JOIN LATERAL (
            SELECT unnest(ARRAY['River', 'Pond']) AS fish_area_type
            WHERE fsl."location" = 'Forest'

            UNION ALL

            SELECT fsl.fish_area_type
            WHERE fsl."location" <> 'Forest') a

        CROSS JOIN (
            VALUES ('sunny'), ('rainy')) AS w(weather)

        CROSS JOIN generate_series(600, 2500, 100) AS h(hour)

        ORDER BY 1, 2, 3, 4, 5;
        """

    fish_spawn_chances_input_query = """
        CREATE OR REPLACE VIEW analysis.fish_spawn_chances_input AS 

        WITH filtered_fish AS (
            SELECT *
            FROM clean.fish_clean fc
            WHERE fc.catch_method = 'rod'
            AND fc.id NOT IN (
                '160', '899', '159', '898', '163',
                '900', '775', '902', '682', '901')),

        filtered_fish_join1 AS (
            SELECT 
                f.id,
                f.weather,
                f.chance_to_spawn,
                fsl."location",
                fsl.fish_area_type,
                fsl.season 
            FROM filtered_fish AS f
            JOIN clean.fish_season_location AS fsl
            ON f.id = fsl.id),

        filtered_fish_join2 AS
            (SELECT 
                f.*, 
                flc.location_chance,
                flc.precedence 
            FROM filtered_fish_join1 AS f
            JOIN clean.fish_locations_clean flc 
            ON f.id = flc.id 
                AND f."location" = flc."location" 
                AND f.fish_area_type = flc.fish_area_type),

        fish_time_hours AS
            (SELECT
                ftr.id,
                hour
            FROM clean.fish_time_ranges ftr
            CROSS JOIN LATERAL generate_series(
                ftr.time_from,
                ftr.time_to - 100, 100) AS hour
            ORDER BY
                ftr.id,
                hour)

        SELECT 
            f.*,
            h."hour" 
        FROM filtered_fish_join2 AS f
        JOIN fish_time_hours h
        ON f.id = h.id;
        """

    sql_utils.execute_sql(fish_conditions_combinations_query)
    sql_utils.execute_sql(fish_spawn_chances_input_query)

if __name__ == "__main__":
    run_fish_analysis_create_views()

