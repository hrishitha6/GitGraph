
def myers_diff(old, new):
    """
    Find the shortest edit script between two lists.
    """

    n = len(old)
    m = len(new)

    max_d = n + m

    # Tracks the furthest position reached
    v = {1: 0}

    # Stores previous search states
    trace = []

    for d in range(max_d + 1):

        trace.append(v.copy())

        for k in range(-d, d + 1, 2):

            if k == -d or (
                k != d and
                v.get(k - 1, -1) < v.get(k + 1, -1)
            ):
                x = v.get(k + 1, 0)

            else:
                x = v.get(k - 1, 0) + 1

            y = x - k

            # Follow matching items diagonally
            while (
                x < n and
                y < m and
                old[x] == new[y]
            ):
                x += 1
                y += 1

            v[k] = x

            # Have we reached the end?
            if x >= n and y >= m:
                return backtrack(trace, old, new)

    return []


def backtrack(trace, old, new):
    """
    Reconstruct the shortest edit script.
    """

    x = len(old)
    y = len(new)

    edits = []

    for d in range(len(trace) - 1, -1, -1):

        v = trace[d]
        k = x - y

        if k == -d or (
            k != d and
            v.get(k - 1, -1) < v.get(k + 1, -1)
        ):
            prev_k = k + 1

        else:
            prev_k = k - 1

        prev_x = v.get(prev_k, 0)
        prev_y = prev_x - prev_k

        # Record matching items
        while x > prev_x and y > prev_y:
            edits.append((" ", old[x - 1]))
            x -= 1
            y -= 1

        if d > 0:

            # Insertion
            if x == prev_x:
                edits.append(("+", new[prev_y]))

            # Deletion
            else:
                edits.append(("-", old[prev_x]))

        x = prev_x
        y = prev_y

    edits.reverse()

    return edits

def diff_files(old_path, new_path):
    # Read both files
    with open(old_path, "r") as file:
        old_content = file.read().splitlines()

    with open(new_path, "r") as file:
        new_content = file.read().splitlines()

    # Compare their contents using Myers
    return myers_diff(old_content, new_content)
