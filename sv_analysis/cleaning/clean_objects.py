from sv_analysis.shared import sql_utils
import sv_analysis.cleaning.cleaning_utils as cleaning

def run_objects_clean():
    # Get the objects data from the raw database
    query = """
            SELECT
                id,
                "Name",
                "Type",
                "Category",
                "Price"
            FROM raw.objects
            """
    objects_df = sql_utils.get_sql_to_df(query)

    # Print information about the DataFrame and standardize column names
    cleaning.print_df_info(objects_df)
    objects_df = cleaning.standardize_column_names(objects_df)

    # Map the category values to their corresponding names
    category_map = {
        0: "Uncategorized",
        -2: "Mineral",
        -4: "Fish",
        -5: "Animal Product",
        -6: "Animal Product",
        -7: "Cooking",
        -8: "Crafting",
        -9: "Big Craftable",
        -12: "Mineral",
        -14: "Animal Product",
        -15: "Resource",
        -16: "Resource",
        -17: "Sell at Pierre's",
        -18: "Animal Product",
        -19: "Fertilizer",
        -20: "Trash",
        -21: "Bait",
        -22: "Fishing Tackle",
        -23: "Sell at Fish Shop",
        -24: "Decor",
        -25: "Cooking",
        -26: "Artisan Goods",
        -27: "Artisan Goods",
        -28: "Monster Loot",
        -29: "Equipment",
        -74: "Seed",
        -75: "Vegetable",
        -79: "Fruit",
        -80: "Flower",
        -81: "Forage",
        -95: "Hat",
        -96: "Ring",
        -97: "Boots",
        -98: "Weapon",
        -99: "Tool",
        -100: "Clothing",
        -101: "Trinket",
        -102: "Book",
        -103: "Skill Book",
        -999: "Litter",
    }
    objects_df["category_name"] = objects_df["category"].map(category_map)

    # Send the cleaned DataFrame to the clean database
    sql_utils.send_df_to_sql(objects_df, "objects_clean")

if __name__ == "__main__":
    run_objects_clean()