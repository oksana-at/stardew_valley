from sv_analysis.shared.config import STARDEW_VALLEY_UNPACKED_CONTENT_DIR
import sv_analysis.parsing.prepare_json_for_import as prepare_json
from sv_analysis.shared.database import engine

def to_full_path(file_name: str):
    """Convert a file name to its full path in the unpacked Stardew Valley content directory."""
    return f"{STARDEW_VALLEY_UNPACKED_CONTENT_DIR}/Data/{file_name}.json"

# tuples of (json_file_name, table_name) to process
items_to_process = [
    ("Objects", "objects"),
    ("Crops", "crops"),
    ("FarmAnimals", "farm_animals"),
]

# Import the transposed JSON data into SQL
for json_file, table_name in items_to_process:
    prepare_json.import_json_to_sql(to_full_path(json_file), table_name, engine, "raw")

# Import fish pond without transposing
prepare_json.import_json_to_sql(to_full_path("FishPondData"), "fish_ponds", engine, "raw", transpose=False)

# Import fish data (fish data is structured differently, so we use a separate function)
prepare_json.import_fish_to_sql(to_full_path("Fish"), "fish", engine, "raw")

# Import fish location and fish areas (crab pots) data (locations data is structured differently, so we use a separate function)
fish_location_df, fish_areas_df = prepare_json.read_location_fish_json_prepare_df(to_full_path("Locations"))
prepare_json.import_df_to_sql(fish_location_df, "fish_locations", engine, "raw")
prepare_json.import_df_to_sql(fish_areas_df, "fish_areas", engine, "raw")