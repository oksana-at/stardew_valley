import pandas as pd
from sv_analysis.shared import sql_utils

def run_add_img_url():
    #=======================
    #OBJECTS
    #=======================

    # Get the data
    query_img_objects = """
                SELECT *
                FROM clean.img_filtered_map_objects
                """
    img_objects_df = sql_utils.get_sql_to_df(query_img_objects)

    query_objects = """
                SELECT *
                FROM clean.objects_clean
                """
    objects_df = sql_utils.get_sql_to_df(query_objects)

    # Generate github urls for images 
    # in the format https://raw.githubusercontent.com/oksana-at/stardew_valley/refs/heads/main/images/Angler.png

    img_objects_df["img_url"] = "https://raw.githubusercontent.com/oksana-at/stardew_valley/refs/heads/main/images/" + img_objects_df["image_filename"]

    # Merge the dfs
    objects_merged = objects_df.merge(img_objects_df, how="left", on=["id", "name"])

    # Drop image_filename (don't need it here but will be saved in img_filtered_map_objects)
    objects_merged = objects_merged.drop(columns=["image_filename"])

    # Update clean.objects_clean
    sql_utils.send_df_to_sql(objects_merged, "objects_clean")

    #=======================
    #ANIMALS
    #=======================

    # Get the data
    query_animals = """
                SELECT *
                FROM clean.animals_clean
                """
    animals_df = sql_utils.get_sql_to_df(query_animals)

    query_img_animals = """
                SELECT *
                FROM clean.img_filtered_map_animals
                """
    img_animals_df = sql_utils.get_sql_to_df(query_img_animals)

    # img_animals_df has colors for chicken and cow and animal_df doesn't
    # Remove Brown/Blue Chicken and Brown Cow rows
    chicken_mask = img_animals_df["id"] == "Brown Chicken"
    blue_chicken_mask = img_animals_df["id"] == "Blue Chicken"
    cow_mask = img_animals_df["id"] == "Brown Cow"
    img_animals_df = img_animals_df[~(chicken_mask | blue_chicken_mask | cow_mask)]

    # Change White Cow to Cow and White Chicken to Chicken
    img_animals_df["id"] = img_animals_df["id"].str.replace({
                                        "White Chicken":"Chicken", 
                                        "White Cow":"Cow"})

    # Generate github urls for images 
    img_animals_df["img_url"] = "https://raw.githubusercontent.com/oksana-at/stardew_valley/refs/heads/main/images/" + img_animals_df["image_filename"]

    # Merge the dfs
    animals_merged = animals_df.merge(img_animals_df, how="left", left_on="id", right_on="id")

    # Drop name (id is a name) and image_filename
    animals_merged = animals_merged.drop(columns=["name", "image_filename"])

    # Update clean.animals_clean
    sql_utils.send_df_to_sql(animals_merged, "animals_clean")

if __name__ == "__main__":
    run_add_img_url()