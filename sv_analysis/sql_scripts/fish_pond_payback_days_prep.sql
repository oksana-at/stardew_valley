-- The following view needs to be created before
--  fish pond payback days analysis
---------------------------------------------
-- UPD.: No need to create this view anymore,
--		 incorporated in the file directly
---------------------------------------------
-- Combines previously calculated daily gold/pond, spawn days and
-- sell prices of items required for population gate quests

CREATE OR REPLACE VIEW analysis.fish_pond_spawn_days_quests AS

WITH pond_gold_day AS (
SELECT 
	fish_id,
	pond_id,
	population,
	ROUND(SUM(daily_chance * avg_stack * produce_price)::numeric,2) AS expected_g
FROM analysis.fish_pond_produce_chances
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3),

quest_expenses AS (
SELECT 
	pg.fish_id,
	pg.population_gate,
	ROUND(AVG(((pg.min_quantity + pg.max_quantity) / 2) 
			* o.price)::NUMERIC,
		2) AS expected_expenses
FROM clean.fish_pond_population_gate_clean pg
LEFT JOIN clean.objects_clean o
ON pg.item_id = o.id
GROUP BY 1,2)

SELECT 
	g.*,
	p.effective_spawn_time AS spawn_days,
	CASE 
		WHEN q.population_gate IS NOT NULL 
		THEN TRUE
		ELSE FALSE
	END AS is_quest,
	q.expected_expenses
FROM pond_gold_day g
LEFT JOIN clean.fish_pond_clean p
ON g.fish_id = p.fish_id
LEFT JOIN quest_expenses q
ON g.fish_id = q.fish_id AND g.population = q.population_gate
ORDER BY g.fish_id, g.population