
from engine.diff import myers_diff

with open("old.txt") as file:
    old = file.read().splitlines()

with open("new.txt") as file:
    new = file.read().splitlines()

result = myers_diff(old, new)

print("GitGraph Myers:")
for operation, line in result:
    print(operation, line)
