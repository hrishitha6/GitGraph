
import hashlib
import zlib
import os
from datetime import datetime, timezone
import stat


def create_object_data(obj_type: str, content: bytes) -> bytes:
    header = f"{obj_type} {len(content)}".encode() + b"\0"
    return header + content


def hash_object(obj_type: str, content: bytes) -> str:
    data = create_object_data(obj_type, content)
    return hashlib.sha1(data).hexdigest()
EMPTY_TREE_HASH = hash_object("tree", b"") 


def write_object(obj_type: str, content: bytes) -> str:
    data = create_object_data(obj_type, content)

    object_hash = hashlib.sha1(data).hexdigest()

    compressed_data = zlib.compress(data)

    folder_name = object_hash[:2]
    file_name = object_hash[2:]

    object_directory = os.path.join(
        ".git", "objects", folder_name
    )

    os.makedirs(object_directory, exist_ok=True)

    object_path = os.path.join(
        object_directory, file_name
    )

    with open(object_path, "wb") as file:
        file.write(compressed_data)

    return object_hash




def write_tree(structure: dict) -> str:
    entries = []

    for name, value in structure.items():

        # If value is a dictionary, it represents a folder
        if isinstance(value, dict) and "__tree_hash__" in value:
            object_hash = value["__tree_hash__"]
            mode = b"40000"
            is_directory = True

        elif isinstance(value, dict):
            object_hash = write_tree(value)
            mode = b"40000"
            is_directory = True

        else:
            object_hash = value
            mode = b"100644"
            is_directory = False

        name_bytes = name.encode()
        hash_bytes = bytes.fromhex(object_hash)

        entry = (
            mode + b" " + name_bytes + b"\0" + hash_bytes
        )

        # Git sorts directories as if their names end in /
        sort_name = name_bytes + (b"/" if is_directory else b"")
        entries.append((sort_name, entry))

    entries.sort(key=lambda item: item[0])

    tree_content = b"".join(
        entry for sort_name, entry in entries
    )

    return write_object("tree", tree_content)

def write_commit(
    tree_hash: str,
    message: str,
    parent_hash: str = None
) -> str:

    timestamp = int(datetime.now(timezone.utc).timestamp())

    identity = "Hrishitha <hrishitha@example.com>"

    commit_content = f"tree {tree_hash}\n"

    # Add parent only if this is not the first commit
    if parent_hash:
        commit_content += f"parent {parent_hash}\n"

    commit_content += (
        f"author {identity} {timestamp} +0000\n"
        f"committer {identity} {timestamp} +0000\n"
        f"\n"
        f"{message}\n"
    )

    return write_object("commit", commit_content.encode())


    return write_object("commit", commit_content.encode())


def update_branch(branch_name: str, commit_hash: str):
    """
    Make a branch point to a particular commit.
    """

    branch_path = os.path.join(
        ".git", "refs", "heads", branch_name
    )

    os.makedirs(os.path.dirname(branch_path), exist_ok=True)

    with open(branch_path, "w") as file:
        file.write(commit_hash + "\n")

def set_head(branch_name: str):
    """
    Tell Git which branch we are currently on.
    """

    with open(".git/HEAD", "w") as file:
        file.write(f"ref: refs/heads/{branch_name}\n")

def get_current_branch() -> str:
    """
    Return the currently active branch name.
    """

    with open(".git/HEAD", "r") as file:
        head_content = file.read().strip()

    prefix = "ref: refs/heads/"

    if not head_content.startswith(prefix):
        raise ValueError("HEAD is detached or invalid")

    return head_content[len(prefix):]

def get_current_commit() -> str:
    """
    Return the commit hash of the current branch.
    """

    branch_name = get_current_branch()

    branch_path = os.path.join(
        ".git", "refs", "heads", branch_name
    )

    with open(branch_path, "r") as file:
        return file.read().strip()

def read_object(object_hash: str) -> bytes:

    folder = object_hash[:2]
    filename = object_hash[2:]

    path = os.path.join(
        ".git", "objects", folder, filename
    )

    with open(path, "rb") as file:
        compressed_data = file.read()

    return zlib.decompress(compressed_data)


def get_commit_parent(commit_hash: str):

    data = read_object(commit_hash)

    header, content = data.split(b"\0", 1)

    lines = content.decode().splitlines()

    for line in lines:
        if line.startswith("parent "):
            return line.split(" ", 1)[1]

        if line == "":
            break

    return None
def reset(branch_name, commit_hash):
    update_branch(branch_name, commit_hash)
def revert_file(previous_content):
    return previous_content
def get_commit_tree(commit_hash):
    data = read_object(commit_hash)

    header, content = data.split(b"\0", 1)

    lines = content.decode().splitlines()

    for line in lines:
        if line.startswith("tree "):
            return line.split(" ", 1)[1]

    return None
def revert_commit(commit_hash):
    parent_hash = get_commit_parent(commit_hash)

    if parent_hash is None:
        raise ValueError("Cannot revert the initial commit")

    previous_tree = get_commit_tree(parent_hash)

    return write_commit(
        previous_tree,
        "Revert commit",
        parent_hash=commit_hash
    )


def write_directory_tree(directory_path: str) -> str:
    structure = {}

    for entry in os.scandir(directory_path):
        name = entry.name
        full_path = entry.path

        if name in {
            ".git", ".DS_Store", "__pycache__",
            ".venv", "venv"
        }:
            continue

        mode = entry.stat(follow_symlinks=False).st_mode

        if stat.S_ISDIR(mode):
            child_tree = write_directory_tree(full_path)

            if child_tree != EMPTY_TREE_HASH:
                structure[name] = {
                    "__tree_hash__": child_tree
                }

        elif stat.S_ISREG(mode):
            with open(full_path, "rb") as file:
                content = file.read()

            structure[name] = write_object("blob", content)

    return write_tree(structure)
