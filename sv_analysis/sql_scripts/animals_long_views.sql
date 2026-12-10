--Transforms analysis.animals_artisan_prices data into a long format
--Needs to be created before proceeding to Tableau

CREATE VIEW analysis.animals_artisan_prices_long AS

SELECT
    a.produce_id,
    a.artisan_product_id,
    q.quality,
    q.produce_price,
    q.artisan_price

FROM analysis.animals_artisan_prices a

CROSS JOIN LATERAL (
    VALUES
        ('normal', a.produce_price_normal, a.artisan_price_normal),
        ('silver', a.produce_price_silver, a.artisan_price_silver),
        ('gold', a.produce_price_gold, a.artisan_price_gold),
        ('iridium', a.produce_price_iridium, a.artisan_price_iridium)
) AS q(quality, produce_price, artisan_price);

-------------------------------------------------------------------------

CREATE OR REPLACE VIEW clean.animals_long AS

SELECT
    id,
    produce_item_id,
    FALSE AS is_deluxe,
    cost,
    house,
    img_url
FROM clean.animals_clean

UNION ALL

SELECT
    id,
    deluxe_produce_item_id AS produce_item_id,
    TRUE AS is_deluxe,
    cost,
    house,
    img_url
FROM clean.animals_clean
WHERE deluxe_produce_item_id IS NOT NULL