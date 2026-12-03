from sv_analysis.analysis.crop_profitability import run_crops_analysis
from sv_analysis.analysis.animal_profitability import run_animals_analysis
from sv_analysis.analysis.fish_profitability import run_fish_analysis
from sv_analysis.analysis.create_sql_views import run_fish_analysis_create_views

def run_all():
    run_crops_analysis()
    run_animals_analysis()
    run_fish_analysis_create_views()
    run_fish_analysis()

def run(cmd: str | None = None):
    if not cmd: 
        print("Write which util to run ([A]nimals, [C]rops, [F]ish, [All] (default))")
        cmd = input().strip().lower()
    
    if cmd == "all":
        run_all()
    elif cmd in ["a", "animals"]:
        run_animals_analysis()
    elif cmd in ["c", "crops"]:
        run_crops_analysis()
    elif cmd in ["f", "fish"]:
        run_fish_analysis_create_views()
        run_fish_analysis()
    else:
        run_all()

if __name__ == "__main__":
    run()
