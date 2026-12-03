import sv_analysis.cleaning.clean_main as cleaning
import sv_analysis.parsing.parsing_main as parsing
import sv_analysis.analysis.analysis_main as analysis

def run():
    print("Write which util to run ([P]arsing, [C]leaning, [A]nalysis, [All] (default))")
    cmd = input().strip().lower()

    if cmd in ["c", "cleaning"]:
        cleaning.run("all")
    elif cmd in ["p", "parsing"]:
        parsing.run("all")
    elif cmd in ["a", "analysis"]:
        analysis.run("all")
    elif cmd in ["", "all"]:
        parsing.run("all")
        cleaning.run("all")

if __name__ == "__main__":
    run()

