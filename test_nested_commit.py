
from engine.objects import (
    write_object,
    write_tree,
    write_commit,
    update_branch,
    set_head
)

# Create file blobs
main_blob = write_object("blob", b"print('Hello GitGraph')")
objects_blob = write_object("blob", b"# Object storage")
diff_blob = write_object("blob", b"# Diff algorithm")

# Create nested project structure
project = {
    "main.py": main_blob,
    "engine": {
        "objects.py": objects_blob,
        "diff.py": diff_blob
    }
}

# Create root tree
root_tree = write_tree(project)

# Create commit
commit_hash = write_commit(
    root_tree,
    "Add nested project structure"
)

# Update our feature branch
update_branch("feature", commit_hash)
set_head("feature")

print("Root tree:", root_tree)
print("New commit:", commit_hash)
