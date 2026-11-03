import pandas as pd
from sv_analysis.cleaning import sql_utils
import sv_analysis.cleaning.cleaning_utils as cleaning

def run_animals_clean():
    # Get the data from the raw database
    query = """
            SELECT
                id,
                "House",
                "PurchasePrice",
                "DaysToMature",
                "DaysToProduce",
                "ProduceItemIds",
                "DeluxeProduceItemIds", 
                "ProduceOnMature",
                "DeluxeProduceMinimumFriendship", 
                "DeluxeProduceCareDivisor",
                "DeluxeProduceLuckMultiplier",
                "Texture",
                "SpriteWidth",
                "SpriteHeight"
            FROM raw.farm_animals
            """
    animals_df = sql_utils.get_sql_to_df(query)

    # Standardize column names
    animals_df = cleaning.standardize_column_names(animals_df)

    # Remove duplicated animals (keep one color variation per animal)
    colors = ["White", "Brown", "Blue"]

    def get_universal_animal_name(name):
        for color in colors:
            prefix = f"{color} "
            if name.startswith(prefix):
                return name[len(prefix):]

        return name

    animals_df["id"] = animals_df["id"].apply(get_universal_animal_name)
    animals_df = animals_df.drop_duplicates(subset="id")

    # Update purchase_price (*2, na for -1); delete the original column
    animals_df["cost"] = pd.to_numeric(
        animals_df["purchase_price"]
        .replace(-1, pd.NA)
        .mul(2)
    )
    animals_df = animals_df.drop(columns=["purchase_price"])

    # Extract id of produce and deluxe produce; delete the original columns
    animals_df["produce_item_id"] = animals_df["produce_item_ids"].apply(
        lambda items: items[0]["ItemId"] if items else pd.NA
    )
    animals_df["deluxe_produce_item_id"] = animals_df["deluxe_produce_item_ids"].apply(
        lambda items: items[0]["ItemId"] if items else pd.NA
    )
    animals_df = animals_df.drop(columns=["produce_item_ids", "deluxe_produce_item_ids"])

    # Reorganize the column order
    animals_df = animals_df[["id", 
                            "house",
                            "cost",
                            "days_to_mature", 
                            "days_to_produce", 
                            "produce_item_id", 
                            "deluxe_produce_item_id", 
                            "produce_on_mature",
                            "deluxe_produce_minimum_friendship",
                            "deluxe_produce_care_divisor",
                            "deluxe_produce_luck_multiplier",
                            "texture",
                            "sprite_width", 
                            "sprite_height"]
                            ]

    # Check info about DataFrame
    cleaning.print_df_info(animals_df)

    # Send the cleaned DataFrame to the clean database
    sql_utils.send_df_to_sql(animals_df, "animals_clean")

if __name__ == "__main__":
    run_animals_clean()
