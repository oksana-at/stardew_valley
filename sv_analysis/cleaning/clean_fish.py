import pandas as pd
from sv_analysis.shared import sql_utils
import sv_analysis.cleaning.cleaning_utils as cleaning

def run_fish_clean():
    # Get the data from the raw database
    query = """
            SELECT
                id,
                "name",
                "catch_method",
                "chance_to_dart",
                "time_ranges",
                "seasons",
                "weather",
                "max_depth", 
                "chance",
                "depth_multiplier", 
                "fishing_level"
            FROM raw.fish
            """
    fish_df = sql_utils.get_sql_to_df(query)

    # Rename chance to change_to_spawn for clarity
    fish_df = fish_df.rename(columns={"chance":"chance_to_spawn"})

    # I noticed that some fish have incorrect seasons, I'll correct them manually
    def change_season(df, fish_name, new_season):
        df.loc[df["name"] == fish_name, "seasons"] = new_season

    change_season(fish_df, "Legend", "spring")
    change_season(fish_df, "Angler", "fall")
    change_season(fish_df, "Crimsonfish", "summer")
    change_season(fish_df, "Midnight Squid", "winter")
    change_season(fish_df, "Spook Fish", "winter")
    change_season(fish_df, "Blobfish", "winter")


    # Handle time ranges - make a separate df
    def prepare_fish_time_ranges(fish_df):
        """Split fish time ranges into one row per time range."""

        time_records = []

        for _, fish in fish_df.iterrows():
            times = str(fish["time_ranges"]).split()

            # Skip missing values
            if pd.isna(fish["time_ranges"]):
                continue

            # Convert times to integers
            times = [int(time) for time in times]

            # Pair consecutive values: from, to
            for i in range(0, len(times), 2):
                time_records.append({
                    "id": fish["id"],
                    "time_from": times[i],
                    "time_to": times[i + 1]
                })

        return pd.DataFrame(
            time_records,
            columns=["id", "time_from", "time_to"]
        )

    fish_time_ranges = prepare_fish_time_ranges(fish_df)

    # Handle seasons - make a separate df
    def prepare_fish_seasons(fish_df):
        """Split seasons into one row per fish-season combination."""

        season_records = []

        for _, fish in fish_df.iterrows():
            if pd.isna(fish["seasons"]):
                continue

            seasons = str(fish["seasons"]).split()

            for season in seasons:
                season_records.append({
                    "id": fish["id"],
                    "season": season
                })

        return pd.DataFrame(
            season_records,
            columns=["id", "season"]
        )

    fish_seasons = prepare_fish_seasons(fish_df)

    # Remove time_ranges, seasons and name columns
    fish_df = fish_df.drop(columns=["time_ranges", "seasons", "name"])


    # Check the info about df
    print("Fish df")
    cleaning.print_df_info(fish_df)
    print("Time ranges")
    cleaning.print_df_info(fish_time_ranges)
    print("Seasons")
    cleaning.print_df_info(fish_seasons)

    # Send the cleaned DataFrames to the clean database
    sql_utils.send_df_to_sql(fish_df, "fish_clean")
    sql_utils.send_df_to_sql(fish_time_ranges, "fish_time_ranges")
    sql_utils.send_df_to_sql(fish_seasons, "fish_seasons")

if __name__ == "__main__":
    run_fish_clean()