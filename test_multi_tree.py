
from engine.objects import write_object, write_tree

# Create two blobs
blob1 = write_object("blob", b"Hello")
blob2 = write_object("blob", b"Welcome to GitGraph")

# Create one tree containing both files
files = {
    "hello.txt": blob1,
    "welcome.txt": blob2
}

tree_hash = write_tree(files)

print("Tree hash:", tree_hash)
