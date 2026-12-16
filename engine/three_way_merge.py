
from engine.diff import myers_diff
from engine.patience import patience_diff


def get_hunks(base, changed, diff_algorithm=myers_diff):
    edits = diff_algorithm(base, changed)

    hunks = []
    old_pos = 0

    hunk_start = None
    replacement = []

    def save_hunk():
        nonlocal hunk_start, replacement

        if hunk_start is not None:
            hunks.append((hunk_start, old_pos, replacement))

        hunk_start = None
        replacement = []

    for operation, line in edits:
        if operation == " ":
            save_hunk()
            old_pos += 1

        elif operation == "-":
            if hunk_start is None:
                hunk_start = old_pos

            old_pos += 1

        elif operation == "+":
            if hunk_start is None:
                hunk_start = old_pos

            replacement.append(line)

    save_hunk()
    return hunks


def hunks_overlap(a, b):
    """
    Check whether two changes overlap or are close enough
    to be grouped into the same conflict region.
    """
    a_start, a_end, a_lines = a
    b_start, b_end, b_lines = b

    if a == b:
        return False

    # Two insertions at the same position conflict.
    if a_start == a_end and b_start == b_end:
        return a_start == b_start

    # An insertion inside or at the boundary of another change.
    if a_start == a_end:
        return b_start <= a_start <= b_end

    if b_start == b_end:
        return a_start <= b_start <= a_end

    # Direct overlap.
    if max(a_start, b_start) <= min(a_end, b_end):
        return True

    # Changes separated by at most one unchanged base line.
    if a_end < b_start:
        return b_start - a_end <= 1

    if b_end < a_start:
        return a_start - b_end <= 1

    return False


def three_way_merge(base, ours, theirs, diff_algorithm=myers_diff):
    """
    Merge two versions using position-aware changes.
    """

    if ours == theirs:
        return ours, False

    if ours == base:
        return theirs, False

    if theirs == base:
        return ours, False

    ours_hunks = get_hunks(base, ours, diff_algorithm)
    theirs_hunks = get_hunks(base, theirs, diff_algorithm)

    # Check for overlapping changes.
    for ours_hunk in ours_hunks:
        for theirs_hunk in theirs_hunks:
            if hunks_overlap(ours_hunk, theirs_hunk):
                return None, True

    # Combine changes from both branches.
    all_hunks = ours_hunks + theirs_hunks

    # Remove identical changes.
    unique_hunks = []

    for hunk in all_hunks:
        if hunk not in unique_hunks:
            unique_hunks.append(hunk)

    # Apply changes in their original file positions.
    unique_hunks.sort(key=lambda h: (h[0], h[1]))

    merged = []
    cursor = 0

    for start, end, replacement in unique_hunks:
        merged.extend(base[cursor:start])
        merged.extend(replacement)
        cursor = end

    merged.extend(base[cursor:])

    return merged, False
