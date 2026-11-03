import pandas as pd
from sv_analysis.cleaning import sql_utils
import sv_analysis.cleaning.cleaning_utils as cleaning

def run_crops_clean():
    # Get the data from the raw database
    query = """
            SELECT
                id,
                "Seasons",
                "DaysInPhase",
                "RegrowDays",
                "HarvestItemId",
                "HarvestMinStack",
                "HarvestMaxStack",
                "Texture",
                "SpriteIndex"
            FROM raw.crops
            """
    crops_df = sql_utils.get_sql_to_df(query)

    # Standardize column names
    crops_df = cleaning.standardize_column_names(crops_df)

    # Add a new column with total growth time (days) for each crop; remove days_in_phase column
    crops_df["days_to_grow"] = crops_df["days_in_phase"].apply(sum)
    crops_df = crops_df.drop(columns=["days_in_phase"])

    # Check harvest min/max stack
    print(crops_df["harvest_min_stack"].unique())
    print(crops_df["harvest_max_stack"].unique())
    print(crops_df[crops_df["harvest_min_stack"].isin([3, 4, 2])])
    # I'll keep harvest_min_stack as num_harvest; remove harvest_max_stack
    crops_df = crops_df.drop(columns=["harvest_max_stack"])
    crops_df = crops_df.rename(columns={"harvest_min_stack": "num_harvest"})

    # Change -1 in regrow_days to NA for crops that don't regrow
    crops_df["regrow_days"] = crops_df["regrow_days"].replace(-1, pd.NA)
    print(crops_df.head())

    # Make a separate DataFrame for the seasons column, which is a crops-season combination per row
    crop_seasons = (
        crops_df[["harvest_item_id", "seasons"]]
        .explode("seasons")
        .rename(columns={"harvest_item_id": "crop_id", "seasons": "season"})
        .reset_index(drop=True)
    )

    # Remove the seasons column from the crops_df DataFrame
    crops_df = crops_df.drop(columns=["seasons"])

    # Reorder the columns in crops_df
    crops_df = crops_df[["id", "days_to_grow", "regrow_days", "harvest_item_id", "num_harvest", "texture", "sprite_index"]]

    # Send the cleaned DataFrames to the clean database
    sql_utils.send_df_to_sql(crops_df, "crops_clean")
    sql_utils.send_df_to_sql(crop_seasons, "crops_seasons")

if __name__ == "__main__":
    run_crops_clean()