import pandas as pd
from sv_analysis.shared import sql_utils
from sv_analysis.cleaning import cleaning_utils as cleaning
import json
import re

def run_fish_ponds_clean():
    #===========================================================
    # FISH POND DATA
    #===========================================================

    # Get the data from the database
    query_fish_pond = """
            SELECT *
            FROM clean.fish_pond_mapped 
            """

    fish_pond_main = sql_utils.get_sql_to_df(query_fish_pond)
    fish_pond_main = cleaning.standardize_column_names(fish_pond_main)

    # Get data on prices to calculate spawn time later
    query_fish_price = """
            SELECT 
                id,
                price
            FROM clean.objects_clean
            WHERE category_name = 'Fish'
            """
    fish_price = sql_utils.get_sql_to_df(query_fish_price)


    # Join tables to get the fish prices; calculate fish spawn time based on prices
    fish_pond_main = fish_pond_main.merge(
        fish_price,
        left_on="fish_id",
        right_on="id",
        how="inner"
    )

    fish_pond = fish_pond_main[["fish_id", "pond_rule_id", "max_population", "spawn_time", "base_min_produce_chance", "base_max_produce_chance", "price"]].copy()

    # Change max_population from -1 to 10
    fish_pond["max_population"] = fish_pond["max_population"].replace(-1, 10)

    # Calculate effective spawn time based on price
    def calculate_spawn_time(row):
        if row["spawn_time"] != -1:
            return row["spawn_time"]

        if row["pond_rule_id"] == 'LegendaryFish':
            return None

        price = row["price"]

        if price <= 30:
            return 1
        elif price <= 80:
            return 2
        elif price <= 120:
            return 3
        elif price <= 250:
            return 4
        else:
            return 5

    fish_pond["effective_spawn_time"] = (fish_pond.apply(calculate_spawn_time, axis=1))

    # Drop irrelevant columns
    fish_pond = fish_pond.drop(columns=["price", "spawn_time"])

    # Final check
    cleaning.print_df_info(fish_pond)
    print(len(fish_pond))

    #===========================================================
    # FISH POND PRODUCE
    #===========================================================

    # Getting the data

    fish_pond_produce = fish_pond_main[["fish_id", "pond_rule_id", "produced_items"]].copy()


    def parse_produce_items(value):
        if isinstance(value, list):
            return value

        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return []

        return []


    produce_rows = []

    for _, fish in fish_pond_produce.iterrows():

        produce_items = parse_produce_items(fish["produced_items"])

        # Extract all fish IDs from the production conditions
        for order, item in enumerate(produce_items):

            condition = item.get("Condition")

            # Keep default rules
            if condition is None:
                applicable = True

            else:
                condition_ids = re.findall(r"\(O\)(\d+)", condition)

                applicable = str(fish["fish_id"]) in condition_ids

            if not applicable:
                continue

            produce_rows.append({
                "fish_id": fish["fish_id"],
                "pond_rule_id": fish["pond_rule_id"],
                "produce_id": item.get("ItemId"),
                "produce_order": order,
                "produce_chance": item.get("Chance"),
                "min_stack": item.get("MinStack"),
                "max_stack": item.get("MaxStack"),
                "required_population": item.get("RequiredPopulation")})

    fish_pond_produce_clean = pd.DataFrame(produce_rows)
    print(fish_pond_produce_clean.head())

    # Remove (O) from produce_id
    fish_pond_produce_clean["produce_id"] = fish_pond_produce_clean["produce_id"].str.replace("(O)", "")

    # Deal with -1 in min/max stack; assuming that -1 means 1
    fish_pond_produce_clean["effective_min_stack"] = (
        fish_pond_produce_clean["min_stack"].replace(-1, 1))

    fish_pond_produce_clean["effective_max_stack"] = (
        fish_pond_produce_clean["max_stack"].replace(-1, 1))

    fish_pond_produce_clean = fish_pond_produce_clean.drop(columns=["min_stack", "max_stack"])

    # A quick check
    cleaning.print_df_info(fish_pond_produce_clean)

    #===========================================================
    # FISH POND POPULATION GATE
    #===========================================================

    fish_pond_population_gate = fish_pond_main[["fish_id", "pond_rule_id", "population_gates"]].copy()

    def parse_population_gates(value):
        if isinstance(value, dict):
            return value

        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return {}

        return {}


    gate_rows = []

    for _, fish in fish_pond_population_gate.iterrows():

        population_gates = parse_population_gates(fish["population_gates"])

        for population, requests in population_gates.items():

            for request in requests:

                parts = request.split()

                item_id = parts[0]

                if len(parts) == 1:
                    min_quantity = 1
                    max_quantity = 1

                elif len(parts) == 2:
                    min_quantity = int(parts[1])
                    max_quantity = min_quantity

                else:
                    min_quantity = int(parts[1])
                    max_quantity = int(parts[2])

                gate_rows.append({
                    "fish_id": fish["fish_id"],
                    "pond_rule_id": fish["pond_rule_id"],
                    "population_gate": int(population),
                    "item_id": item_id.replace("(O)", ""),
                    "min_quantity": min_quantity,
                    "max_quantity": max_quantity
                })


    fish_pond_gates_clean = pd.DataFrame(gate_rows)

    # Checking the data
    cleaning.print_df_info(fish_pond_gates_clean)

    # Sending the cleaned data to the database
    sql_utils.send_df_to_sql(fish_pond, "fish_pond_clean")
    sql_utils.send_df_to_sql(fish_pond_produce_clean, "fish_pond_produce_clean")
    sql_utils.send_df_to_sql(fish_pond_gates_clean, "fish_pond_population_gate_clean")

if __name__ == "__main__":
    run_fish_ponds_clean()