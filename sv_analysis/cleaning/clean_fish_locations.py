import pandas as pd
from sv_analysis.shared import sql_utils
import sv_analysis.cleaning.cleaning_utils as cleaning

def run_fish_locations_clean():
    # Get the data from the raw database
    query = """
            SELECT
                "location",
                "Chance",
                "FishAreaId",
                "IsBossFish",
                "Precedence",
                "Id"
            FROM raw.fish_locations
            """
    fish_locations_df = sql_utils.get_sql_to_df(query)

    # Standardize column names
    fish_locations_df = cleaning.standardize_column_names(fish_locations_df)

    print("Before cleaning:")
    cleaning.print_df_info(fish_locations_df)
    print("Rows:", len(fish_locations_df))

    # Keep caldera lava eel (is recorded several times for different depth, I keep the record with depth 5; doesn't have id, so I'll insert one)
    caldera_eel = (
            fish_locations_df["location"].eq("Caldera")
            & fish_locations_df["id"].astype("string").eq("LavaEel_Depth5")
        )
    fish_locations_df.loc[caldera_eel, "id"] = "(O)162"

    # Keep only object IDs
    fish_locations_df = fish_locations_df[
            fish_locations_df["id"].astype("string").str.startswith("(O)", na=False)
        ]

    # Remove rows containing multiple IDs
    fish_locations_df = fish_locations_df[~fish_locations_df["id"].str.contains(r"\|", na=False)]

    # Keep relevant locations
    locations_to_keep = [
            "Town", "Beach", "Mountain", "Forest", "BugLand",
            "Sewer", "Desert", "Woods", "WitchSwamp", "Submarine",
            "IslandSouth", "IslandSouthEast", "IslandSouthEastCave",
            "IslandWest", "IslandNorth", "Caldera", "UndergroundMine"
        ]

    fish_locations_df = fish_locations_df[fish_locations_df["location"].isin(locations_to_keep)]

    # Fill in fishing areas
    area_mapping = {
            "River": "River",
            "Ocean": "Ocean",
            "Lake": "Pond",  # Forest's named Lake area is its pond
            "Freshwater": "Freshwater",
            "Pond": "Pond",
        }

    location_mapping = {
            "Town": "River",
            "Beach": "Ocean",
            "Mountain": "Lake",
            "Forest": "All",
            "BugLand": "BugLand",
            "Sewer": "Sewer",
            "Desert": "Pond",
            "Woods": "Pond",
            "WitchSwamp": "WitchSwamp",
            "Submarine": "Submarine",
            "IslandSouth": "Ocean",
            "IslandSouthEast": "Ocean",
            "IslandSouthEastCave": "Ocean",
            "IslandWest": "Freshwater",
            "IslandNorth": "River",
            "Caldera": "Caldera",
            "UndergroundMine": "UndergroundMine",
        }

    fish_locations_df["fish_area_id"] = (
            fish_locations_df["fish_area_id"]
            .map(area_mapping)
            .fillna(fish_locations_df["location"].map(location_mapping))
        )

    # Remove (O) in IDs
    fish_locations_df["id"] = fish_locations_df["id"].str.replace("(O)", "")

    # Rename some columns for clarity
    fish_locations_df = fish_locations_df.rename(columns={
            "chance":"location_chance", 
            "fish_area_id":"fish_area_type", 
            "is_boss_fish":"is_legendary"}
        )

    # Remove duplicates
    fish_locations_df = fish_locations_df.drop_duplicates()

    # Fix Goby area type
    is_goby = fish_locations_df["id"].eq("Goby")
    fish_locations_df.loc[is_goby, "fish_area_type"] = "River"

    
    # Final check
    print("After cleaning")
    cleaning.print_df_info(fish_locations_df)
    print("Rows:", len(fish_locations_df))

    # I noticed that squid is repeated 3 times because it contains rows connected to squid festival
    # Keep only the usual squid
    fish_locations_df = fish_locations_df[~(
        fish_locations_df["id"].eq("151")
        & fish_locations_df["location_chance"].ne(1)
    )]

    # I'll manually add rows for Lava Eel, Ice Pip and Stonefish
    new_locations = pd.DataFrame([
        {
            "location": "UndergroundMine",
            "location_chance": None,
            "fish_area_type": "Floor20",
            "is_legendary": False,
            "precedence": None,
            "id": 158
        },
        {
            "location": "UndergroundMine",
            "location_chance": None,
            "fish_area_type": "Floor60",
            "is_legendary": False,
            "precedence": None,
            "id": 161
        },
        {
            "location": "UndergroundMine",
            "location_chance": None,
            "fish_area_type": "Floor100",
            "is_legendary": False,
            "precedence": None,
            "id": 162
        }
    ])

    fish_locations_df = pd.concat(
        [fish_locations_df, new_locations],
        ignore_index=True)

    # Fix mine floors for the rest of UndergroundMine fish
    mine_floor_mapping = {
    "153": [20, 60, 100],
    "156": [20, 60],
    "157": [20, 60]}

    mine_mask = (
        (fish_locations_df["location"] == "UndergroundMine")
        & fish_locations_df["id"].astype(str).isin(mine_floor_mapping))

    # Separate rows that need expansion
    mine_rows = fish_locations_df.loc[mine_mask].copy()
    other_rows = fish_locations_df.loc[~mine_mask].copy()

    # Create one row per floor
    mine_rows["fish_area_type"] = (
        mine_rows["id"]
        .astype(str)
        .map(mine_floor_mapping))

    mine_rows = mine_rows.explode("fish_area_type")

    # Add the floor to the area name
    mine_rows["fish_area_type"] = (
        "Floor" + mine_rows["fish_area_type"].astype(str))

    # Recombine
    fish_locations_df = pd.concat(
        [other_rows, mine_rows],
        ignore_index=True)

    # Send the cleaned DataFrames to the clean database
    sql_utils.send_df_to_sql(fish_locations_df, "fish_locations_clean")


if __name__ == "__main__":
    run_fish_locations_clean()