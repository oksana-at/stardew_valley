import pandas as pd
from itertools import permutations
import numpy as np
from sv_analysis.shared import sql_utils

#========================
# FISH SPAWN CHANCES
#========================

#----------------------------------------------------------------
# NOTE
# The following code calculates the spawn probabilities of fish 
# based on their location, area type, season, weather, and hour. 
# It also calculates the expected gold of each fish based on its spawn probability and price.

# The analysis does not include legendary, quest and crab pot fish.

# When casting a rod, the game forms a queue of fish that are eligible to spawn based on the current conditions.
# Precedence is used to determine the order in which fish are considered for spawning.
# If precedence is equal, the order of fish is randomized.

# The base formula for calculating the spawn probability of a fish is:
# spawn_probability = spawn multiplier - max(0, min depth - actual depth) + fishing level / 50
# This analysis assumes:
    # The player has a fishing level of 10, which adds 0.2 to the spawn probability.
    # The rod is cast at the depth of 5, so the depth penalty is 0.
    # No additional items such as bait or tackle are used, so no additional multipliers are applied.
    # The fish is always caught as a result of the mini-game.
    # Caught fish always have base quality.

# The spawn probability is calculated statistically for each fish in the eligible group.
# For fish with equal precedence, all possible orders are considered, and the average spawn probability is calculated.
# Therefore, the spawn probability in the analysis does not guarantee the same result as in the game,
# but it provides a statistical estimate of the likelihood of each fish spawning under the given conditions.
#-----------------------------------------------------------------

def run_fish_analysis():
    # Get the data from the database
    query_comb = """
        SELECT *
        FROM analysis.fish_conditions_combinations
        """
    conditions = sql_utils.get_sql_to_df(query_comb)

    query_fish = """
        SELECT *
        FROM analysis.fish_spawn_chances_input
        """
    fish_combination = sql_utils.get_sql_to_df(query_fish)

    query_prices = """
        SELECT 
            fc.id,
            oc.price 
        FROM clean.fish_clean fc
        LEFT JOIN clean.objects_clean oc
        ON fc.id = oc.id 
        """
    fish_prices = sql_utils.get_sql_to_df(query_prices)


    def calculate_fish_group_spawn_chance(fish_group):
        """
        Calculate the spawn probability for a group of fish 
        based on their individual spawn chances and precedence.
        """

        df = fish_group.copy().reset_index(drop=True)

        # Calculate individual pass probabilities
        df["spawn_rate"] = (
            df["chance_to_spawn"] + 0.2).clip(upper=0.9)

        df["pass_chance"] = (
            df["location_chance"] * df["spawn_rate"])

        # if df["precedence"].isna().any():
        #     raise ValueError("Missing precedence values.")

        if not df["pass_chance"].between(0, 1).all():
            raise ValueError("Invalid pass probabilities.")

        df["spawn_probability"] = 0.0

        remaining_probability = 1.0

        for precedence, group in df.groupby("precedence", sort=True):

            indices = group.index.tolist()
            q_values = df.loc[indices, "pass_chance"].tolist()

            probability_sums = [0.0] * len(indices)

            orders = permutations(range(len(indices)))
            n_orders = 0

            for order in orders:

                remaining = 1.0

                for position in order:

                    q = q_values[position]

                    probability_sums[position] += remaining * q
                    remaining *= (1 - q)

                n_orders += 1

            # Assign average probabilities
            for position, idx in enumerate(indices):

                df.at[idx, "spawn_probability"] = (
                    remaining_probability
                    * probability_sums[position]
                    / n_orders)

            # Probability that all fish in this group fail
            remaining_probability *= np.prod(
                1 - np.array(q_values))

        df = df[["id", "location", "fish_area_type", "season", "weather", "hour", 
                                "group_area_type", "group_weather", "spawn_probability"]]

        return df


    def filter_eligible_fish(condition, fish_combination):
        """
        Filter fish based on the condition from fish_conditions_combinations.
        """

        # Match location, season and hour
        mask = (
                (fish_combination["location"] == condition.location) &
                (fish_combination["season"] == condition.season) &
                (fish_combination["hour"] == condition.hour))

        # Match area type
        area_types = [condition.fish_area_type, "All"]
        mask &= fish_combination["fish_area_type"].isin(area_types)

        # Match weather
        weather_types = [condition.weather, "both"]
        mask &= fish_combination["weather"].isin(weather_types)

        # Get eligible fish
        eligible = fish_combination.loc[mask].copy()

        # Add condition combination information
        eligible["group_area_type"] = condition.fish_area_type
        eligible["group_weather"] = condition.weather

        return eligible

    def filter_and_calculate_spawn_chance(conditions, fish_combinations):
        """
        Filter eligible fish based on the condition and calculate their spawn probabilities.

        Spawn chances of fish with special fishing mechanics are inserted manually.
        """
        results = []

        special_fish_map = {
            ("UndergroundMine", "158"): 0.075,
            ("UndergroundMine", "161"): 0.0645,
            ("UndergroundMine", "162"): 0.054,
            ("Caldera", "162"): 0.5}
        
        for condition in conditions.itertuples(index=False):
            eligible_fish = filter_eligible_fish(condition, fish_combinations)
            
            if eligible_fish.empty:
                continue

            # Separate special fish
            #missing_mask = eligible_fish[["location_chance", "precedence"]].isna().any(axis=1)
            special_mask = eligible_fish.apply(
                lambda row: (row["location"], row["id"]) in special_fish_map, axis=1)

            special_fish = eligible_fish[special_mask].copy()
            regular_fish = eligible_fish[~special_mask].copy()

            # Get spawn probabilities for regular fish
            spawn_prob_reg = calculate_fish_group_spawn_chance(regular_fish)

            # Assign spawn probabilities for special fish
            if not special_fish.empty:
                special_fish["spawn_probability"] = special_fish.apply(
                    lambda row: special_fish_map.get((row.location, str(row.id)), pd.NA), axis=1)

                special_fish = special_fish[["id", "location", "fish_area_type", "season", "weather", "hour",
                                        "group_area_type", "group_weather", "spawn_probability"]]
            
                # Combine results
                spawn_probabilities = pd.concat([spawn_prob_reg, special_fish], ignore_index=True)
            else:
                spawn_probabilities = spawn_prob_reg

            results.append(spawn_probabilities)

        return pd.concat(results, ignore_index=True)

    def calculate_expected_value(fish_chances, fish_prices):
        """
        Calculate the expected value for each fish based on their spawn chances and prices.
        """
        fish_chances = fish_chances.merge(fish_prices, on="id", how="left")
        fish_chances["expected_gold"] = round(fish_chances["spawn_probability"] * fish_chances["price"], 2)

        return fish_chances[["id", "location", "group_area_type", "season", "group_weather", "hour",
                            "spawn_probability", "expected_gold"]]


    #=====================
    # FISH POND PRODUCE
    #=====================

    #----------------------------------------------------------------------------------------------
    # NOTE
    # The following code calculates daily chances of produce being produced by a pond.
    # Daily chances are not the same as individual chances of produce being produced.
    # Daily chances account for the overall chance of a pond production (based on population),
    #   and the order in which individual produce is checked.
    # The final prices are a statistical estimate based on chances of produce
    #   and do not represent an actual amount of gold per pond.
    #-----------------------------------------------------------------------------------------------

    # Get the data
    # The query accounts for roe prices depending on fish sell prices
    query = """
        SELECT
            sub.fish_id,
            sub.pond_rule_id,
            sub.produce_id,
            sub.produce_order,
            sub.produce_chance,
            sub.required_population,
            sub.effective_min_stack,
            sub.effective_max_stack,
            CASE 
                WHEN sub.produce_id = '812' 
                THEN FLOOR((sub.fish_price/2)+30)
                ELSE o.price
            END AS produce_price
        FROM
            (SELECT 
                f.*,
                o.price AS fish_price
            FROM clean.fish_pond_produce_clean f
            LEFT JOIN clean.objects_clean o
            ON f.fish_id = o.id) sub
        LEFT JOIN clean.objects_clean o
        ON sub.produce_id = o.id
        """

    fish_pond_produce = sql_utils.get_sql_to_df(query)

    def calculate_daily_produce_chance(df):
        """
        Calculate the daily chance of producing each item for each fish and population.
        """

        df = df.copy().reset_index(drop=True)

        populations = range(1, 11)
        unique_fish = df["fish_id"].unique()

        produce_chances = {"fish_id": [],
                        "pond_id": [],
                        "population": [], 
                        "produce_id": [], 
                        "daily_chance": [],
                        "avg_stack": [],
                        "produce_price": []}

        for population in populations:
            # Filter by an individual fish and id
            for fish in unique_fish:
                fish_data = df[(df["fish_id"] == fish) & (df["required_population"] <= population)]
                fish_data = (fish_data
                            .sort_values(by="produce_order", ascending=True)
                            .reset_index(drop=True))

                if fish_data.empty:
                    continue
                
                # Exceptions for legendary fish
                is_legendary = fish_data["pond_rule_id"].iloc[0] == "LegendaryFish"

                # Legendary fish always have pond production chance 0.5
                if is_legendary:
                    pond_production_chance = 0.5
                else:
                    pond_production_chance = (0.08 * population) + 0.15
                
                # Legendary fish have population 1 only
                if is_legendary and population > 1:
                    continue
                
                # The probability the the previous produce fails
                failure_chance = 1.0

                for produce in fish_data.itertuples():
                    daily_chance = produce.produce_chance * pond_production_chance * failure_chance

                    # Calculate avg stacks and additional roe chances
                    avg_stack = (produce.effective_min_stack + produce.effective_max_stack) / 2
                    if produce.produce_id == '812':
                        avg_stack += 0.25

                    # Append the results
                    produce_chances["fish_id"].append(fish)
                    produce_chances["pond_id"].append(produce.pond_rule_id)
                    produce_chances["population"].append(population)
                    produce_chances["produce_id"].append(produce.produce_id)
                    produce_chances["daily_chance"].append(daily_chance)
                    produce_chances["avg_stack"].append((avg_stack))
                    produce_chances["produce_price"].append(produce.produce_price)

                    failure_chance *= (1 - produce.produce_chance)
        
        return pd.DataFrame(produce_chances)

    #=========================
    # FISH POND PAYBACK PERIOD
    #=========================

    #-----------------------------------------------------
    # The analysis focuses on calculating:
    #   - days to reach population 10
    #   - days to break even with construction pond (5000g)
    #       with raw produce selling prices
    #
    # Assumptions:
    #   - Every pond starts with one fish.
    #   - No further fish is added manually by a player.
    #   - Legendary fish can't spawn, so the analysis
    #       only considers payback days for them
    #   - Fish with 999999 spawn days doesn't increase population
    #       in the analysis, so payback days only are considered
    #   - Pond construction cost is 5000g;
    #       the analysis doesn't include stone and seaweed
    #       needed for pond construction.
    #   - A quest is triggered when fish pond reaches max available capacity
    #       + fish spawn time period.
    #   - The cost of items required for increasing population gates
    #       is estimated in their sell prices and is averaged.
    #   - Quests are completed on the day they appear.
    #   - Fish spawn time period resets after completing a quest.
    #   - The estimated daily gold/pond is based on population at the start of the day:
    #       e.g. if on day 3, the population increases to 2, estimated gold/pond
    #            is still for population 1
    #-----------------------------------------------------

    query = """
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
            """
    pond_profitability = sql_utils.get_sql_to_df(query)

    def simulate_fish_pond(
            fish_pond_df, 
            construction_cost = 5000,
            initial_population = 1):

        """
        Simulates an in-game day of a fish pond.
        
        Calculates days to reach population 10 and
        days to recoup pond construction.

        Accepts one fish pond with all populations. 
        """

        df = fish_pond_df.copy().set_index("population")

        # Get spawn days value
        spawn_days = df["spawn_days"].iloc[0]
        is_legendary = df["pond_id"].iloc[0] == 'LegendaryFish'

        if is_legendary:
            can_spawn = False
            target_population = 1
        else:
            spawn_days = float(spawn_days)

            if spawn_days > 500:
                can_spawn = False
                target_population = 1
            else:
                can_spawn = True
                target_population = 10

        # Initial state
        population = initial_population
        remaining_investment = -construction_cost
        spawn_timer = 0

        fish_id = df["fish_id"].iloc[0]
        pond_id = df["pond_id"].iloc[0]

        results = []

        # Day 0
        results.append({
            "fish_id": fish_id,
            "pond_id": pond_id,
            "days_since_construction": 0,
            "current_population": population,
            "target_population": target_population,
            "daily_profit": 0,
            "event": "start",
            "remaining_investment": remaining_investment})
        
        # Start the day
        days = 0
        completed_quests = set()

        while population < target_population or remaining_investment < 0:
            days += 1

            population_start = population
            current = df.loc[population]

            expected_gold = float(current["expected_g"])
            is_quest = current["is_quest"]

            expected_expenses = current["expected_expenses"]
            if pd.isna(expected_expenses):
                expected_expenses = 0

            quest_expenses = 0
            event = "none"

            if can_spawn:
                spawn_timer += 1

                if spawn_timer >= spawn_days:
                    spawn_timer = 0

                    if population < target_population:

                        if is_quest and population not in completed_quests:
                            quest_expenses = float(expected_expenses)
                            completed_quests.add(population)
                            event = "quest"
                        else:
                            population += 1
                            event = "spawn"

            daily_profit = expected_gold - quest_expenses
            remaining_investment += daily_profit

            # Save results
            results.append({
                "fish_id": fish_id,
                "pond_id": pond_id,
                "days_since_construction": days,
                "current_population": population,
                "target_population": target_population,
                "daily_profit": daily_profit,
                "event": event,
                "remaining_investment": remaining_investment})

            # Check if break-in even possible:
            if population == target_population and remaining_investment < 0:
                if expected_gold <= 0:
                    raise ValueError(
                        f"""Fish {fish_id} cannot break even
                        at its max population""")
        
        return pd.DataFrame(results)


    def concat_simulate_fish_pond(fish_pond_df):
        """
        Uses simulate_fish_pond() for each pond and
        concatenates the results into one df.

        For analysis.fish_pond_spawn_days_quests
        """

        results = []

        for _, group in fish_pond_df.groupby(["fish_id", "pond_id"]):
            fish_results = simulate_fish_pond(group)
            results.append(fish_results)

        return pd.concat(results, ignore_index=True)


    #============================
    # SEND DATA TO THE DATABASE
    #============================
    # I'll comment it out since it takes some time to run

    # Calculate spawn chances and expected gold
    # spawn_chances = filter_and_calculate_spawn_chance(conditions, fish_combination)
    # calculated_expected_gold = calculate_expected_value(spawn_chances, fish_prices)
    # calculated_expected_gold = calculated_expected_gold.drop_duplicates()
    # sql_utils.send_df_to_sql(calculated_expected_gold, "fish_spawn_chances", schema="analysis")

    # Calculate fish pond produce chances for different populations
    # pond_produce_chances = calculate_daily_produce_chance(fish_pond_produce)
    # sql_utils.send_df_to_sql(pond_produce_chances, "fish_pond_produce_chances", schema="analysis")

    # Calculate payback period for pond construction in raw produce
    # pond_payback = concat_simulate_fish_pond(pond_profitability)
    # sql_utils.send_df_to_sql(pond_payback, "fish_pond_payback", schema="analysis")
    

if __name__ == "__main__":
    run_fish_analysis()