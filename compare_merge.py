
from pathlib import Path
from engine.three_way_merge import three_way_merge

CASE_DIR = Path("../merge-case-valid")

def read_lines(filename):
    path = CASE_DIR / filename

    with open(path, "r", encoding="utf-8") as file:
        return file.read().splitlines()


base = read_lines("base.txt")
ours = read_lines("ours.txt")
theirs = read_lines("theirs.txt")
actual = read_lines("actual.txt")

result, conflict = three_way_merge(base, ours, theirs)

print("GitGraph merge conflict:", conflict)

if not conflict:
    print("Matches actual Git result:", result == actual)
    print("GitGraph lines:", len(result))
    print("Actual Git lines:", len(actual))
else:
    print("GitGraph detected a conflict.")
