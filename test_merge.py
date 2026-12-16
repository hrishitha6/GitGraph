
from engine.merge import find_merge_base
from engine.objects import (
    write_object,
    write_tree,
    write_commit
)

# Create a sample blob and tree
blob = write_object("blob", b"Hello Git")
tree = write_tree({"sample.txt": blob})

# Create common starting commit
c1 = write_commit(tree, "Initial commit")

# Create two separate branches of history
c2 = write_commit(tree, "Main change", c1)

c3 = write_commit(tree, "Feature change", c1)

# Find their common ancestor
result = find_merge_base(c2, c3)

print("Main commit:", c2)
print("Feature commit:", c3)
print("Merge base:", result)
print("Expected:", c1)

print("Correct:", result == c1)
