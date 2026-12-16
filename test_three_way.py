
from engine.three_way_merge import three_way_merge

base = [
    "Apple",
    "Banana",
    "Orange"
]

ours = [
    "Apple",
    "Banana",
    "Orange",
    "Mango"
]

theirs = [
    "Apple",
    "Banana",
    "Orange",
    "Grapes"
]

result, conflict = three_way_merge(
    base, ours, theirs
)

print("Conflict:", conflict)

if not conflict:
    print("\nMerged result:")
    for line in result:
        print(line)
else:
    print("Merge conflict detected!")
