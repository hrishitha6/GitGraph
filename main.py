
from engine.objects import (
    write_object,
    write_tree,
    write_commit,
    update_branch,
    set_head,
    get_current_branch,
    get_current_commit
)
from engine.objects import revert_file

# STEP 1: Read our sample file
with open("sample.txt", "rb") as file:
    content = file.read()

# STEP 2: Create a blob
blob_hash = write_object("blob", content)

# STEP 3: Create a tree
tree_hash = write_tree("sample.txt", blob_hash)

# STEP 4: Create a commit
commit_hash = write_commit(
    tree_hash,
    "My first mini-git commit"
)

# STEP 5: Point main to this commit
update_branch("main", commit_hash)

# STEP 6: Set HEAD to main
set_head("main")

# STEP 7: Display current information
print("Commit:", commit_hash)
print("Current branch:", get_current_branch())
print("Current commit:", get_current_commit())
# Create feature branch at the current commit
update_branch("feature", get_current_commit())

# Switch HEAD to feature
set_head("feature")

print("Switched to:", get_current_branch())
old_content = ["Hello"]
new_content = ["Hello World"]

reverted_content = revert_file(old_content)

print(reverted_content)