from sv_analysis.cleaning.clean_animals import run_animals_clean
from sv_analysis.cleaning.clean_crops import run_crops_clean
from sv_analysis.cleaning.clean_fish_locations import run_fish_locations_clean
from sv_analysis.cleaning.clean_fish_ponds import run_fish_ponds_clean
from sv_analysis.cleaning.clean_fish_season_location import run_fish_season_location_clean
from sv_analysis.cleaning.clean_fish import run_fish_clean
from sv_analysis.cleaning.clean_objects import run_objects_clean
from sv_analysis.cleaning.fish_ponds_tags import run_fish_pond_tags
from sv_analysis.cleaning.filter_and_move_images import run_filter_and_move_images
from sv_analysis.cleaning.add_img_url import run_add_img_url


def run_fish():
    print("1. Fish")
    run_fish_clean()
    print("2. Fish Locations")
    run_fish_locations_clean()
    print("3. Fish-Season-Locations")
    run_fish_season_location_clean()
    print("4. Fish Pond Tags")
    run_fish_pond_tags()
    print("5. Fish Ponds")
    run_fish_ponds_clean()

def run_images():
    run_filter_and_move_images()
    run_add_img_url()

def run_all():
    print("Objects")
    run_objects_clean()
    print("Crops")
    run_crops_clean()
    print("Animals")
    run_animals_clean()
    print("Fish")
    run_fish()
    print("Images")
    run_images()


def run(cmd: str | None = None):
    if not cmd: 
        print("Write which util to run ([O]bjects, [A]nimals, [C]rops, [F]ish, [I]mages, [All] (default))")
        cmd = input().strip().lower()
    
    if cmd == "all":
        run_all()
    elif cmd in ["o", "objects"]:
        run_objects_clean()
    elif cmd in ["a", "animals"]:
        run_animals_clean()
    elif cmd in ["c", "crops"]:
        run_crops_clean()
    elif cmd in ["f", "fish"]:
        run_fish()
    elif cmd in ["i", "images"]:
        run_images()
    else:
        run_all()

if __name__ == "__main__":
    run()
