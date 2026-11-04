import sv_analysis.cleaning.clean_main as cleaning
import sv_analysis.parsing.parsing_main as parsing

def run():
    print("Write which util to run ([C]leaning, [P]arsing, [All] (default))")
    cmd = input().strip().lower()

    if cmd in ["c", "cleaning"]:
        cleaning.run("all")
    elif cmd in ["p", "parsing"]:
        parsing.run("all")
    elif cmd in ["", "all"]:
        parsing.run("all")
        cleaning.run("all")

if __name__ == "__main__":
    run()

