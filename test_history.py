
from engine.objects import (
    write_object,
    write_tree,
    write_commit,
    get_commit_parent
)

# Create a sample blob and tree
blob = write_object("blob", b"Hello Git")
tree = write_tree({"sample.txt": blob})

# Create first commit
commit1 = write_commit(tree, "Initial commit")

# Create second commit with commit1 as parent
commit2 = write_commit(
    tree,
    "Second commit",
    commit1
)

print("First commit:", commit1)
print("Second commit:", commit2)

print("Parent of commit 1:", get_commit_parent(commit1))
print("Parent of commit 2:", get_commit_parent(commit2))
