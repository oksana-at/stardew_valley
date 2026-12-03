--Transforms analysis.crop_artisan_profit data into a long format
--Long format is more suitable to work with in Tableau
--Needs to be created before proceeding to Tableau

CREATE VIEW analysis.crop_artisan_profit_long AS

SELECT
    crop_id,
    'Keg' AS processing_method,
    keg_type AS product_type,
    keg_price AS price,
    keg_processing_days AS processing_days,
    keg_gold_day AS gold_day,
    keg_increase AS increase
FROM analysis.crops_artisan_profit cap 
WHERE keg_type IS NOT NULL

UNION ALL

SELECT
    crop_id,
    'Jar' AS processing_method,
    jar_type AS product_type,
    jar_price AS price,
    jar_processing_days AS processing_days,
    jar_gold_day AS gold_day,
    jar_increase AS increase
FROM analysis.crops_artisan_profit cap 
WHERE jar_type IS NOT NULL

UNION ALL

SELECT
    crop_id,
    'Dehydrator' AS processing_method,
    dehydrator_type AS product_type,
    dehydrator_price AS price,
    dehydrator_processing_days AS processing_days,
    dehydrator_gold_day AS gold_day,
    dehydrator_increase AS increase
FROM analysis.crops_artisan_profit cap 
WHERE dehydrator_type IS NOT NULL;