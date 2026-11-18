import pandas as pd
from sv_analysis.shared import sql_utils
import sv_analysis.cleaning.cleaning_utils as cleaning

def run_fish_season_location_clean():
    # Get the data from the database
    query_fish = """
            SELECT
                "id",
                "name",
                "seasons"
            FROM raw.fish
            """
    fish_df = sql_utils.get_sql_to_df(query_fish)

    query_locations = """
            SELECT
                "id",
                "location", 
                "fish_area_type"
            FROM clean.fish_locations_clean
            """
    locations_df = sql_utils.get_sql_to_df(query_locations)

    # Join fish with their locations
    fish_locations = fish_df.merge(
        locations_df,
        on="id",
        how="left"
    )

    # Change seasons for Ginger Island, Witch Swamp, Submarine, Woods, Sewers, BugLand
    is_ginger_island = fish_locations["location"].str.startswith(
        "Island", na=False)
    is_submarine = fish_locations["location"].eq("Submarine")
    is_witch = fish_locations["location"].eq("WitchSwamp")
    is_woods = fish_locations["location"].eq("Woods")
    is_sewers = fish_locations["location"].eq("Sewer")
    is_bugland = fish_locations["location"].eq("BugLand")
    is_goby = fish_locations["name"].eq("Goby")


    def change_seasons(mask, seasons):
        fish_locations.loc[mask, "seasons"] = seasons

    # Change Super Cucumber and Catfish first
    is_super_cucumber = fish_locations["name"].eq("Super Cucumber")
    change_seasons(is_super_cucumber, "summer fall")

    is_catfish = fish_locations["name"].eq("Catfish")
    change_seasons(is_catfish, "spring fall")


    masks_all_season = [is_ginger_island, is_witch, is_woods, is_sewers, is_bugland, is_goby]
    for mask in masks_all_season:
        change_seasons(mask, "spring summer fall winter") 

    change_seasons(is_submarine, "winter")

    # Change other inaccurate things
    is_legend = fish_locations["name"].eq("Legend")
    is_crimsonfish = fish_locations["name"].eq("Crimsonfish")
    is_angler = fish_locations["name"].eq("Angler")
    

    change_seasons(is_legend, "spring")
    change_seasons(is_crimsonfish, "summer")
    change_seasons(is_angler, "fall")
    fish_locations.loc[is_goby, "fish_area_type"] = "Waterfalls"
    
    # Split seasons into individual rows
    fish_locations["season"] = fish_locations["seasons"].str.split()
    fish_locations = fish_locations.explode("season")

    # Drop original seasons column and fish name
    fish_locations = fish_locations.drop(columns=["seasons", "name"])

    # Check for duplicates
    print(fish_locations.duplicated(keep=False).sum())

    # Reset index
    fish_locations = fish_locations.reset_index(drop=True)

    # Final check
    cleaning.print_df_info(fish_locations)
    # Seasons and locations are missing for crab pot fish, and it's okay
    print(fish_locations[fish_locations["location"].isna()])


    # Send the cleaned DataFrame to the clean database
    sql_utils.send_df_to_sql(fish_locations, "fish_season_location")

if __name__ == "__main__":
    run_fish_season_location_clean()
