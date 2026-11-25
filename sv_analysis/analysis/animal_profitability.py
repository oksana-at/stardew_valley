from sv_analysis.shared import sql_utils
import pandas as pd
import numpy as np
import random

def run_animals_analysis():
    rng = random.Random()

    # Get the data
    query_animals = """
        SELECT * FROM clean.animals_clean
        """
    animals = sql_utils.get_sql_to_df(query_animals)

    query_objects = """
        SELECT * FROM clean.objects_clean
        """
    objects = sql_utils.get_sql_to_df(query_objects)

    # Merge the datasets
    animals_produce = animals.merge(objects, how="left", left_on="produce_item_id", right_on="id")
    animals_produce = animals_produce.merge(objects, how="left", left_on="deluxe_produce_item_id", right_on="id")
    animals_produce = animals_produce.rename(
        columns={
            "id_x":"animal",
            "cost":"animal_cost",
            "name_x":"produce_name",
            "price_x":"produce_price",
            "name_y":"deluxe_produce_name",
            "price_y":"deluxe_produce_price"})
    animals_produce = animals_produce[["animal", "animal_cost", "days_to_mature", "days_to_produce", 
                                    "produce_on_mature", "produce_item_id", "produce_name", "produce_price", 
                                    "deluxe_produce_item_id", "deluxe_produce_name", "deluxe_produce_price",
                                    "deluxe_produce_minimum_friendship", "deluxe_produce_care_divisor", 
                                    "deluxe_produce_luck_multiplier"]]

    #======================
    # ANIMAL PROFITABILITY
    #======================

    # Simulate daily production for 112 days (an in-game year)
    # Starting from buying an animal
    # Consider season, weather, quality and luck
    def calculate_quality(friendship, rng, mood=255):
        """
        Determines product quality based on friendship and mood.
        """
        quality_score = friendship / 1000 - (1 - mood / 225)

        # Iridium quality
        if quality_score > 0.95:
            if rng.random() < quality_score / 2:
                return "Iridium"

        # Gold quality 
        if rng.random() < quality_score / 2:
                return "Gold"
            
        # Silver quality
        if rng.random() < quality_score:
            return "Silver"

        return "Normal"

    def calculate_truffle_quality(rng, foraging_level=10):
        """
        Truffle quality is calculated differently. 
        It follows the foraging mechanics.

        This analysis will assume Foraging level 10
        """

        # Gold quality
        if rng.random() < foraging_level / 30:
            return "Gold"

        # Silver quality
        if rng.random() < foraging_level / 15:
            return "Silver"

        return "Normal"

    def generate_daily_luck(rng):
        """
        Generates daily luck value from -0.1 to 0.1
        """
        luck_values = np.round(np.arange(-0.1, 0.1005, 0.001), 3)

        return rng.choice(luck_values)


    def can_pigs_produce(season, day, rng, green_rain_day):
        """
        Accounts for rain probabilities in each season and 
        returns whether a pig can produce on that day.

        True - it's not raining or winter and pigs can produce

        False - it's raining or winter and pigs can't produce
        """
        forced_rain = {
            "summer":[13, 26, green_rain_day]}

        forced_sunny = {
            "spring":[1, 13, 24],
            "summer":[1, 11, 28],
            "fall":[1, 16, 27]}

        # Forced weather
        for key, values in forced_sunny.items():
            if season == key and day in values:
                return True

        if season == "summer" and day in forced_rain["summer"]:
            return False

        if season == "winter":
            return False

        # Spring and fall: 18.3% chance of rain or storm
        if season in ["spring", "fall"]:
            bad_weather_prob = 0.183
        # Summer: chance of rainy weather increases every day
        elif season == "summer":
            bad_weather_prob = 0.12 + 0.003 * day
        else:
            raise ValueError(f"Unknown season: {season}")
        
        return rng.random() >= bad_weather_prob


    def generate_year_luck_weather(rng):

        # Select Green Rain day once per simulated year
        possible_green_rain_days = [5, 6, 7, 14, 15, 16, 18, 23]
        green_rain_day = rng.choice(possible_green_rain_days)

        conditions = []

        seasons = ["spring", "summer", "fall", "winter"]

        for season in seasons:
            for day in range(1, 29):
                daily_luck = generate_daily_luck(rng)
                pigs_produce = can_pigs_produce(season, day, rng, green_rain_day)

                conditions.append({
                    "season": season,
                    "day": day,
                    "daily_luck": daily_luck,
                    "pigs_produce": pigs_produce
                })

        return pd.DataFrame(conditions)

    def calculate_deluxe_probability(
        animal,
        friendship,
        daily_luck,
        mood=255,
        mood_modifier=1.5):

        # Animal has no deluxe produce
        if pd.isna(animal.deluxe_produce_item_id):
            return 0

        # Friendship requirement not met
        if friendship < animal.deluxe_produce_minimum_friendship:
            return 0

        probability = (
            (friendship + mood * mood_modifier)
            / animal.deluxe_produce_care_divisor)

        # Daily luck applies to ducks and rabbits
        if animal.animal in ["Duck", "Rabbit"]:
            probability += daily_luck

        return max(0, min(1, probability))

    # Prepare a produce price lookup
    def get_produce_price_lookup(animals_produce):
        """
        Extracts produce prices for animals and produce.

        Return a dictionary to be used in simulate_animal_production.
        """
        regular_prices = animals_produce[
            ["animal", "produce_name", "produce_price"]].rename(columns={
            "produce_name": "product",
            "produce_price": "price"})

        deluxe_prices = animals_produce[
            ["animal", "deluxe_produce_name", "deluxe_produce_price"]].rename(columns={
            "deluxe_produce_name": "product",
            "deluxe_produce_price": "price"})

        product_prices = pd.concat(
            [regular_prices, deluxe_prices],
            ignore_index=True).dropna(subset=["product"])
        
        return product_prices


    def simulate_animal_production(animal, daily_conditions, price_lookup, rng):
        """
        Simulate animal daily production for 112 days (in-game year).

        Assumptions: 
        - Animals are fed and petted daily
        - Animals are never left outside at night
        - Animals' mood is fixed at maximum 255
        - Animal start friendship is 0
        - Animals receive +15 friendship points daily
        with an exception for cows, sheep, and goats who
        receive +20 friendship points on days they produce
        - Friendship points are added after an animal producing
        - Daily luck and weather are generated 
        (accounting for weather seasonal probabilities)
        - Foraging level 10 (for truffle quality check)
            and no Botanist profession
        """
        # Settings
        mood = 255
        mood_modifier = 1.5

        friendship = 0
        max_friendship = 1000
        daily_friendship_gain = 15
        bonus_friendship_animals = ["Cow", "Sheep", "Goat"]

        quality_multipliers = {
            "Normal": 1,
            "Silver": 1.25,
            "Gold": 1.5,
            "Iridium": 2}

        daily_revenue = []

        # Animal parameters
        days_to_mature = animal.days_to_mature
        days_to_produce = animal.days_to_produce
        age = 0

        for conditions in daily_conditions.itertuples():
            day = conditions.day
            daily_luck = conditions.daily_luck
            day_revenue = 0

            # Check maturity
            is_mature = age >= days_to_mature

            # Check production schedule
            is_production_day = False

            if is_mature:
                days_since_mature = age - days_to_mature

                if animal.produce_on_mature:
                    is_production_day = (
                        days_since_mature % days_to_produce == 0)
                else:
                    is_production_day = (
                        days_since_mature > 0
                        and days_since_mature % days_to_produce == 0)

            # Pigs use weather eligibility instead of production intervals
            if animal.animal == "Pig":
                is_production_day = (
                    is_mature and conditions.pigs_produce)

            produced_today = False

            if is_production_day:

                # Pig production
                if animal.animal == "Pig":

                    if rng.random() < 0.9999:

                        truffle_count = 1
                        extra_probability = friendship / 1500

                        while rng.random() < extra_probability:
                            truffle_count += 1

                        for _ in range(truffle_count):

                            quality = calculate_truffle_quality(rng)

                            product_name = animal.produce_name

                            unit_price = price_lookup[(animal.animal, product_name)]
                            day_revenue += np.floor(
                                unit_price * quality_multipliers[quality])

                        produced_today = True

                # Other animals
                else:

                    deluxe_probability = calculate_deluxe_probability(
                        animal,
                        friendship,
                        daily_luck,
                        mood,
                        mood_modifier)

                    is_deluxe = rng.random() < deluxe_probability

                    if is_deluxe:
                        product_name = animal.deluxe_produce_name
                    else:
                        product_name = animal.produce_name

                    quality = calculate_quality(friendship, rng, mood)

                    unit_price = price_lookup[(animal.animal, product_name)]
                    day_revenue += np.floor(unit_price * quality_multipliers[quality])

                    produced_today = True

            # Store revenue for the day
            daily_revenue.append(day_revenue)
            # Update friendship and age
            friendship_gain = daily_friendship_gain

            if (produced_today and animal.animal in bonus_friendship_animals):
                friendship_gain += 5

            friendship = min(
                max_friendship,
                friendship + friendship_gain)

            age += 1

        return {
            "animal": animal.animal, 
            "yearly_revenue": sum(daily_revenue),
            "animal_gold_day": round((sum(daily_revenue)/112),2),
            "daily_revenue": daily_revenue}


    def run_animal_simulations(animals_produce, n_simulations=1000, seed=None):
        """
        Simulate animal production for one in-game year n times.

        Returns yearly and daily revenue for each animal.
        """
        rng = random.Random(seed)

        product_prices = get_produce_price_lookup(animals_produce)
        price_lookup = {(row.animal, row.product): row.price 
                        for row in product_prices.itertuples()}

        simulation_results = []

        for simulation in range(n_simulations):

            # Generate shared daily conditions for this year
            daily_conditions = generate_year_luck_weather(rng)

            # Simulate every animal
            animals = animals_produce.apply(
                lambda animal: simulate_animal_production(
                    animal,
                    daily_conditions,
                    price_lookup,
                    rng),
                axis=1)
            for result in animals:
                result["simulation"] = simulation + 1
                simulation_results.append(result)

        return pd.DataFrame(simulation_results)


    def get_avg_gold_day(simulation_results):
        """
        Averages simulation results and returns average yearly revenue 
        and gold per day.
        """
        animal_gold_day = (simulation_results
                        .groupby("animal")
                        .agg(
                            avg_yearly_revenue=("yearly_revenue", "mean"),
                            avg_gold_day=("animal_gold_day", "mean"), 
                            median_yearly_revenue=("yearly_revenue", "median"),
                            median_gold_day=("animal_gold_day", "median"))
                            .reset_index())
        return animal_gold_day.round(2)


    def get_animal_payback_days(simulation_results, animals_produce):
        """
        Calculate animal purchase cost payback period for each simulation.
        """
        # Get purchase cost
        animal_costs = (animals_produce.drop_duplicates("animal")
                        .set_index("animal")["animal_cost"]
                        .to_dict())

        payback_results = []

        for result in simulation_results.itertuples():
            animal_cost = animal_costs[result.animal]

            cumulative_revenue = np.cumsum(result.daily_revenue)
            # Find the first day the animal pays for itself
            indices = np.flatnonzero(cumulative_revenue >= animal_cost)
            if len(indices) > 0:
                payback_day = indices[0] + 1
            else:
                payback_day = np.nan

            payback_results.append({
                "animal":result.animal, 
                "simulation":result.simulation, 
                "payback_days":payback_day})
        
        payback_df = pd.DataFrame(payback_results)

        # Average the payback days
        animal_payback_days = (payback_df
                            .groupby("animal")
                            .agg(
                                avg_payback_days=("payback_days", "mean"),
                                median_payback_days=("payback_days", "median"))
                                .reset_index()) 
        return animal_payback_days.round(2)

    # =============
    # ARTISAN GOODS
    #==============

    animals_artisan = get_produce_price_lookup(animals_produce)

    # Map animal produce to their corresponding artisan goods
    artisan_products_map = {
        "Egg": "Mayonnaise",
        "Void Egg": "Void Mayonnaise",
        "Golden Egg": "Mayonnaise",
        "Duck Egg": "Duck Mayonnaise",
        "Wool": "Cloth",
        "Dinosaur Egg": "Dinosaur Mayonnaise",
        "Milk": "Cheese",
        "Goat Milk": "Goat Cheese",
        "Truffle": "Truffle Oil",
        "Ostrich Egg": "Mayonnaise",
        "Large Egg": "Mayonnaise",
        "Large Milk": "Cheese",
        "L. Goat Milk": "Goat Cheese"}

    animals_artisan["artisan_product"] = (
        animals_artisan["product"].map(artisan_products_map))

    # Merge with objects df to get ids and prices
    animals_artisan = (animals_artisan.merge(
        objects[["id", "name", "price"]],
        left_on="artisan_product",
        right_on="name",
        how="left").rename(columns={
        "id": "artisan_product_id",
        "price_x": "produce_price_normal",
        "price_y": "artisan_unit_price"})
        .drop(columns="name"))

    animals_artisan = (animals_artisan.merge(
        objects[["id", "name"]],
        left_on="product",
        right_on="name",
        how="left").rename(columns={
            "id":"produce_id"})
        .drop(columns="name")
        .drop_duplicates(subset=["animal", "product"])
        .reset_index(drop=True))

    # Some produce have exceptions:
    # - Large Egg, Golden Egg, Large Milk, and L. Goat Milk of any quality
    #   produce gold quality artisan goods and their prices are higher
    # - One Golden Egg of any quality produces 3 gold quality Mayonnaises 
    # - One Ostrich Egg produces 10 Mayonnaises of the same quality as an egg
    # - Wool has a chance to produce 2 pieces of Cloth:
    #       - normal quality - 0% chance
    #       - silver quality - 10% chance
    #       - gold quality - 50% chance
    #       - iridium quality - 100%
    #   Cloth itself doesn't have quality

    # Assign accurate prices based on produce type and add quantities 
    artisan_price_normal_overrides = {
        "Large Egg": 285,
        "Golden Egg": 285,
        "Large Milk": 345,
        "L. Goat Milk": 600}

    animals_artisan["artisan_unit_price"] = (
        animals_artisan["product"]
        .map(artisan_price_normal_overrides)
        .fillna(animals_artisan["artisan_unit_price"]))

    artisan_quantity = {
        "Golden Egg": 3,
        "Ostrich Egg": 10}

    animals_artisan["artisan_quantity"] = (
        animals_artisan["product"]
        .map(artisan_quantity)
        .fillna(1)
        .astype(int))

    # Calculate prices for produce of different quality
    quality_multipliers = {
        "normal": 1,
        "silver": 1.25,
        "gold": 1.5,
        "iridium": 2}

    for quality, multiplier in quality_multipliers.items():
        animals_artisan[f"produce_price_{quality}"] = (
            np.floor(animals_artisan["produce_price_normal"] * multiplier)
            .astype(int))

    # Calculate total artisan price for produce of different qualities
    for quality in quality_multipliers:
        animals_artisan[f"artisan_price_{quality}"] = (
            animals_artisan["artisan_unit_price"]
            * animals_artisan["artisan_quantity"])

    # Change wool data
    wool_quantities = {
        "normal": 1,
        "silver": 1.1,
        "gold": 1.5,
        "iridium": 2}

    for quality, quantity in wool_quantities.items():
        animals_artisan.loc[
            animals_artisan["product"] == "Wool",
            f"artisan_price_{quality}"] = 470 * quantity

    # Change Ostrich Egg data
    ostrich_prices = {
        "normal": 190,
        "silver": 237,
        "gold": 285,
        "iridium": 380}

    for quality, price in ostrich_prices.items():
        animals_artisan.loc[
            animals_artisan["product"] == "Ostrich Egg",
            f"artisan_price_{quality}"] = price * 10

    animals_artisan = (animals_artisan[["produce_id", "artisan_product_id", 
                                    "produce_price_normal", "produce_price_silver", 
                                    "produce_price_gold", "produce_price_iridium",
                                    "artisan_price_normal", "artisan_price_silver", 
                                    "artisan_price_gold", "artisan_price_iridium"]]
                                    .drop_duplicates()
                                    .reset_index(drop=True))

    #======================
    # SEND TO THE DATABASE
    #======================

    # Run the simulation and save the results
    # It takes some time to simulate, so I'll comment it out for now
    # simulation = run_animal_simulations(animals_produce, n_simulations=1000)
    # animal_gold_day = get_avg_gold_day(simulation)
    # animal_payback = get_animal_payback_days(simulation, animals_produce)

    # sql_utils.send_df_to_sql(animal_gold_day, "animals_raw_profit", schema="analysis")
    # sql_utils.send_df_to_sql(animal_payback, "animals_payback_days", schema="analysis")
    # sql_utils.send_df_to_sql(animals_artisan, "animals_artisan_prices", schema="analysis")

if __name__ == "__main__":
    run_animals_analysis()