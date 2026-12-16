
from collections import Counter
from bisect import bisect_left

from engine.diff import myers_diff


def find_unique_lines(old, new):
    old_count = Counter(old)
    new_count = Counter(new)

    old_positions = {
        line: index
        for index, line in enumerate(old)
        if old_count[line] == 1
    }

    return [
        (old_positions[line], index)
        for index, line in enumerate(new)
        if new_count[line] == 1 and line in old_positions
    ]


def longest_increasing_subsequence(pairs):
    if not pairs:
        return []

    tails = []
    tail_indices = []
    previous = [-1] * len(pairs)

    for i, (old_index, _) in enumerate(pairs):
        position = bisect_left(tails, old_index)

        if position == len(tails):
            tails.append(old_index)
            tail_indices.append(i)
        else:
            tails[position] = old_index
            tail_indices[position] = i

        if position > 0:
            previous[i] = tail_indices[position - 1]

    result = []
    current = tail_indices[-1]

    while current != -1:
        result.append(pairs[current])
        current = previous[current]

    return result[::-1]


def patience_diff(old, new):
    """Patience diff with recursive gap processing and Myers fallback."""
    if old == new:
        return [(" ", line) for line in old]

    pairs = find_unique_lines(old, new)
    anchors = longest_increasing_subsequence(pairs)

    if not anchors:
        return myers_diff(old, new)

    result = []
    old_start = 0
    new_start = 0

    for old_index, new_index in anchors:
        result.extend(
            patience_diff(
                old[old_start:old_index],
                new[new_start:new_index]
            )
        )

        result.append((" ", old[old_index]))
        old_start = old_index + 1
        new_start = new_index + 1

    result.extend(
        patience_diff(old[old_start:], new[new_start:])
    )

    return result
