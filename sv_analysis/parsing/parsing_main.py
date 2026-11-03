from sv_analysis.shared.config import STARDEW_VALLEY_UNPACKED_CONTENT_DIR
from sv_analysis.shared.config import ANIMALS_HTML_DIR, FISH_HTML_DIR, CROPS_HTML_DIR, ARTISAN_HTML_DIR
import sv_analysis.parsing.prepare_json_for_import as prepare_json
from sv_analysis.shared.database import engine
from sv_analysis.parsing import image_scraper
import os

def assert_file_exists(file_path: str, file_name: str):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File {file_name}.json is missing in content directory")
    
def to_full_path(file_name: str):
    """Convert a file name to its full path in the unpacked Stardew Valley content directory."""
    full_path = f"{STARDEW_VALLEY_UNPACKED_CONTENT_DIR}/Data/{file_name}.json"
    assert_file_exists(full_path, file_name)
    return full_path

def import_objects():
    prepare_json.import_json_to_sql(to_full_path("Objects"), "objects", engine, "raw")
    
def import_crops():
    prepare_json.import_json_to_sql(to_full_path("Crops"), "crops", engine, "raw")

def import_animals():
    prepare_json.import_json_to_sql(to_full_path("FarmAnimals"), "farm_animals", engine, "raw")

def import_fish():
    # Import fish pond without transposing
    prepare_json.import_json_to_sql(to_full_path("FishPondData"), "fish_ponds", engine, "raw", transpose=False)

    # Import fish data (fish data is structured differently, so we use a separate function)
    prepare_json.import_fish_to_sql(to_full_path("Fish"), "fish", engine, "raw")

    # Import fish location and fish areas (crab pots) data
    fish_location_df, fish_areas_df = prepare_json.read_location_fish_json_prepare_df(to_full_path("Locations"))
    prepare_json.import_df_to_sql(fish_location_df, "fish_locations", engine, "raw")
    prepare_json.import_df_to_sql(fish_areas_df, "fish_areas", engine, "raw")

def import_images():
    # Import image directory data
    html_dirs = [ANIMALS_HTML_DIR, FISH_HTML_DIR, CROPS_HTML_DIR, ARTISAN_HTML_DIR]
    image_df = image_scraper.prepare_image_df(html_dirs)
    prepare_json.import_df_to_sql(image_df, "images", engine, "raw")

def import_all():
    import_objects()
    import_animals()
    import_crops()
    import_fish()
    import_images()

def run(cmd: str | None = None):
    if not cmd: 
        print("Write which util to run ([O]bjects, [A]nimals, [C]rops, [F]ish, [I]mages, [All] (default))")
        cmd = input().strip().lower()

    try:
        if cmd == "all":
            import_all()
        elif cmd in ["o", "objects"]:
            import_objects()
        elif cmd in ["a", "animals"]:
            import_animals()
        elif cmd in ["c", "crops"]:
            import_crops()
        elif cmd in ["f", "fish"]:
            import_fish()
        elif cmd in ["i", "images"]:
            import_images()
        else:
            import_all()
    except FileNotFoundError as e:
        print(f"Error parsing data: {e}")
    except:
        print("Unknown error during data parsing")

if __name__ == "__main__":
    run()
