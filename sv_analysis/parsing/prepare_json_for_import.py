import pandas as pd
from sqlalchemy.dialects.postgresql import JSONB
import json


def read_json_prepare_df(json_file_path, transpose=True):
    """Read a JSON file and prepare it as a DataFrame."""

    df = pd.read_json(json_file_path)

    # Transpose so each game object becomes a row
    if transpose:
        df = df.transpose()

        # Turn the index into a regular column
        df = df.reset_index()
        df = df.rename(columns={"index": "id"})

    return df


def get_json_columns(df):
    """Get a list of columns that contain dictionaries or lists."""

    # Find columns that need JSONB storage
    json_columns = []

    for column in df.columns:
        contains_dict_or_list = df[column].apply(
            lambda value: isinstance(value, (dict, list))
        ).any()

        if contains_dict_or_list:
            json_columns.append(column)

    print(f"Columns to store as JSONB: {json_columns}")

    return {
        column: JSONB()
        for column in json_columns
    }

def import_df_to_sql(df, table_name, engine, schema="raw"):
    """Import a DataFrame into PostgreSQL."""

    print(f"Rows to import: {len(df)}")

    # Import the DataFrame into PostgreSQL
    with engine.begin() as connection:
        df.to_sql(
            name=table_name,
            con=connection,
            schema=schema,
            if_exists="replace",
            index=False,
            dtype=get_json_columns(df)
        )

    print(f"Successfully imported {len(df)} rows into {schema}.{table_name}")


def import_json_to_sql(json_file_path, table_name, engine, schema="raw", transpose=True):
    """Read, prepare, and import JSON data into PostgreSQL."""
    df = read_json_prepare_df(json_file_path, transpose=transpose)
    import_df_to_sql(df, table_name, engine, schema=schema)


def read_fish_json_prepare_df(json_file_path):
    """Read fish JSON and split records into named columns."""

    with open(json_file_path, "r", encoding="utf-8") as file:
        fish_data = json.load(file)

    records = []

    for fish_id, fish_string in fish_data.items():
        fields = fish_string.split("/")

        # Common fields
        record = {
            "id": str(fish_id),
            "name": fields[0],
            "catch_method": "trap" if fields[1] == "trap" else "rod",
        }

        if record["catch_method"] == "trap":
            # Crab-pot fish format
            record.update({
                "chance": float(fields[2]),
                "unused_trap_field": fields[3],
                "location": fields[4],
                "min_size": int(fields[5]),
                "max_size": int(fields[6]),
            })

        else:
            # Fishing-rod fish format
            record.update({
                "chance_to_dart": int(fields[1]),
                "darting_randomness": fields[2],
                "min_size": int(fields[3]),
                "max_size": int(fields[4]),
                "time_ranges": fields[5],
                "seasons": fields[6],
                "weather": fields[7],
                "unused_rod_locations": fields[8],
                "max_depth": int(fields[9]),
                "chance": float(fields[10]),
                "depth_multiplier": float(fields[11]),
                "fishing_level": int(fields[12]),
                "first_catch_tutorial_eligible":
                    fields[13].lower() == "true",
            })

        records.append(record)

    return pd.DataFrame(records)

def import_fish_to_sql(json_file_path, table_name, engine, schema="raw"):
    """Prepare fish data and upload it to PostgreSQL."""

    # Prepare the DataFrame
    fish_df = read_fish_json_prepare_df(json_file_path)
    import_df_to_sql(fish_df, table_name, engine, schema=schema)


def read_location_fish_json_prepare_df(json_file_path):
    """Extract fish entries and fish areas (crab pots) from Locations.json."""

    with open(json_file_path, "r", encoding="utf-8") as file:
        locations = json.load(file)

    fish_records = []
    fish_area_records = []

    for location_name, location_data in locations.items():

        # Extract all fish entries
        for fish in location_data.get("Fish", []) or []:
            fish_records.append({
                "location": location_name,
                **fish
            })

        # Extract all named fish areas
        for area_id, area_data in (
            location_data.get("FishAreas", {}) or {}
        ).items():
            fish_area_records.append({
                "location": location_name,
                "fish_area_id": area_id,
                **area_data
            })

    # Convert records into DataFrames
    location_fish_df = pd.DataFrame(fish_records)
    location_fish_areas_df = pd.DataFrame(fish_area_records)

    return location_fish_df, location_fish_areas_df
