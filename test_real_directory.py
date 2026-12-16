
from engine.objects import write_directory_tree

root_hash = write_directory_tree(".")

print("Actual project root tree:", root_hash)
