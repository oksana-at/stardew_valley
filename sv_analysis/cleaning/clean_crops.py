import pandas as pd
from sv_analysis.shared import sql_utils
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
                "ExtraHarvestChance"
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

    # Later in the exploratory analysis (sv_analysis\eda\crops.ipynb), 
    # I noticed that there are some unwanted records and one record is missing,
    # so I'm going to clean it here

    # Remove irrelevant records
    crops_to_remove = ["16", "396", "404", "412", "771", "889"]
    crops_df = crops_df[~crops_df["harvest_item_id"].isin(crops_to_remove)]

    # Add Tea Leaves
    crops_df.loc[len(crops_df)] = ["251", ["Spring", "Summer", "Fall"], 1, "815", 1, 0, 20]
    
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
    crops_df = crops_df[["id", "days_to_grow", "regrow_days", "harvest_item_id", "num_harvest", "extra_harvest_chance"]]

    # Send the cleaned DataFrames to the clean database
    #sql_utils.send_df_to_sql(crops_df, "crops_clean")
    #sql_utils.send_df_to_sql(crop_seasons, "crops_seasons")

if __name__ == "__main__":
    run_crops_clean()