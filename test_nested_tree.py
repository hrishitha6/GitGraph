
from engine.objects import write_object, write_tree

# Create file blobs
main_blob = write_object("blob", b"print('Hello GitGraph')")
objects_blob = write_object("blob", b"# Object storage")
diff_blob = write_object("blob", b"# Diff algorithm")

# Describe our project structure
project = {
    "main.py": main_blob,
    "engine": {
        "objects.py": objects_blob,
        "diff.py": diff_blob
    }
}

# Build the root tree
root_tree = write_tree(project)

print("Root tree:", root_tree)
