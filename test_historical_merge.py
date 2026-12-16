
from pathlib import Path
from engine.three_way_merge import three_way_merge

case_dir = Path("../merge-case-valid")

base = (case_dir / "base.txt").read_text().splitlines()
ours = (case_dir / "ours.txt").read_text().splitlines()
theirs = (case_dir / "theirs.txt").read_text().splitlines()
actual = (case_dir / "actual.txt").read_text().splitlines()

merged, conflict = three_way_merge(base, ours, theirs)

print("Historical merge test")
print("---------------------")
print("Conflict detected:", conflict)

if not conflict:
    print("Matches actual Flask result:", merged == actual)
    print("Our merged lines:", len(merged))
    print("Actual result lines:", len(actual))
else:
    print("Our engine reported a conflict.")
