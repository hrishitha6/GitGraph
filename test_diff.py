
from engine.diff import myers_diff

old = ["Apple", "Banana", "Orange"]

new = ["Apple", "Mango", "Orange"]

result = myers_diff(old, new)

print("DIFF RESULT")
print("-----------")

for operation, line in result:
    print(operation, line)
