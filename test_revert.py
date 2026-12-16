from engine.objects import (
    write_object,
    write_tree,
    write_commit,
    revert_commit,
    get_commit_tree,
    get_commit_parent
)

# Commit A: Original content
blob_a = write_object("blob", b"Hello")
tree_a = write_tree({"hello.txt": blob_a})
commit_a = write_commit(tree_a, "Original version")

# Commit B: Changed content
blob_b = write_object("blob", b"Hello World")
tree_b = write_tree({"hello.txt": blob_b})
commit_b = write_commit(
    tree_b,
    "Updated version",
    parent_hash=commit_a
)

# Revert Commit B
revert_hash = revert_commit(commit_b)

# Verify
print("Original commit:", commit_a)
print("Changed commit:", commit_b)
print("Revert commit:", revert_hash)

print("Revert points to previous tree:",
      get_commit_tree(revert_hash) == tree_a)

print("Revert has changed commit as parent:",
      get_commit_parent(revert_hash) == commit_b)