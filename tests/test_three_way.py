
from engine.three_way_merge import three_way_merge



def test_independent_additions_merge_without_conflict():
    base = ["Apple", "Banana", "Orange"]

    # Mango is inserted between Banana and Orange
    ours = ["Apple", "Banana", "Mango", "Orange"]

    # Grapes is inserted after Orange
    theirs = ["Apple", "Banana", "Orange", "Grapes"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is False
    assert result == [
        "Apple",
        "Banana",
        "Mango",
        "Orange",
        "Grapes"
    ]



def test_identical_changes_do_not_conflict():
    base = ["Apple", "Banana"]
    ours = ["Apple", "Mango"]
    theirs = ["Apple", "Mango"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is False
    assert result == ours


def test_conflicting_changes_detect_conflict():
    base = ["Apple", "Banana", "Orange"]

    ours = ["Apple", "Mango", "Orange"]

    theirs = ["Apple", "Grapes", "Orange"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is True
    assert result is None


def test_adjacent_deletion_and_modification_conflict():
    base = ["Apple", "Banana", "Orange"]

    # Branch 1 deletes Banana
    ours = ["Apple", "Orange"]

    # Branch 2 modifies the adjacent Orange
    theirs = ["Apple", "Banana", "Orange Juice"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is True
    assert result is None


def test_identical_deletions_do_not_conflict():
    base = ["Apple", "Banana", "Orange"]

    ours = ["Apple", "Orange"]
    theirs = ["Apple", "Orange"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is False
    assert result == ["Apple", "Orange"]


def test_replacement_and_independent_addition_merge():
    base = ["Apple", "Banana", "Orange"]

    # Branch 1 replaces Banana with Mango
    ours = ["Apple", "Mango", "Orange"]

    # Branch 2 adds Grapes at the end
    theirs = ["Apple", "Banana", "Orange", "Grapes"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is False
    assert result == ["Apple", "Mango", "Orange", "Grapes"]


def test_different_insertions_at_same_position_conflict():
    base = ["Apple", "Orange"]

    ours = ["Apple", "Mango", "Orange"]

    theirs = ["Apple", "Grapes", "Orange"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is True
    assert result is None


def test_multiple_independent_changes_merge():
    base = [
        "Apple",
        "Banana",
        "Orange",
        "Pineapple",
        "Watermelon"
    ]

    # Branch 1 deletes Banana
    ours = [
        "Apple",
        "Orange",
        "Pineapple",
        "Watermelon"
    ]

    # Branch 2 changes Watermelon
    theirs = [
        "Apple",
        "Banana",
        "Orange",
        "Pineapple",
        "Strawberry"
    ]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is False
    assert result == [
        "Apple",
        "Orange",
        "Pineapple",
        "Strawberry"
    ]


def test_adjacent_deletion_and_replacement_conflict():
    base = ["Apple", "Banana", "Orange", "Grapes"]

    # Branch 1 deletes Banana
    ours = ["Apple", "Orange", "Grapes"]

    # Branch 2 replaces Orange with Mango
    theirs = ["Apple", "Banana", "Mango", "Grapes"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is True
    assert result is None


def test_insertion_at_start_of_replacement_conflicts():
    base = ["Apple", "Banana", "Orange"]

    ours = ["Apple", "Mango", "Orange"]

    theirs = ["Apple", "Grapes", "Banana", "Orange"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is True
    assert result is None


def test_insertion_at_end_of_replacement_conflicts():
    base = ["Apple", "Banana", "Orange"]

    ours = ["Apple", "Mango", "Orange"]

    theirs = ["Apple", "Banana", "Grapes", "Orange"]

    result, conflict = three_way_merge(base, ours, theirs)

    assert conflict is True
    assert result is None
