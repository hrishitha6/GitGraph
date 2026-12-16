
from engine.objects import write_object, write_tree


def test_write_tree_creates_valid_hash():
    blob_hash = write_object("blob", b"Hello Git")

    tree_hash = write_tree({
        "sample.txt": blob_hash
    })

    assert len(tree_hash) == 40
    assert all(c in "0123456789abcdef" for c in tree_hash)
