
from engine.objects import write_object, write_tree, write_commit
from engine.merge import find_merge_base


def test_find_merge_base():
    blob = write_object("blob", b"Hello Git")
    tree = write_tree({"sample.txt": blob})

    common = write_commit(tree, "Initial commit")
    main = write_commit(tree, "Main change", common)
    feature = write_commit(tree, "Feature change", common)

    result = find_merge_base(main, feature)

    assert result == common
