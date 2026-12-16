
from engine.diff import myers_diff


# Calculate the minimum number of insertions and deletions.
def shortest_edit_count(old, new):
    rows = len(old) + 1
    cols = len(new) + 1

    dp = [[0] * cols for _ in range(rows)]

    for i in range(len(old)):
        for j in range(len(new)):
            if old[i] == new[j]:
                dp[i + 1][j + 1] = dp[i][j] + 1
            else:
                dp[i + 1][j + 1] = max(
                    dp[i][j + 1],
                    dp[i + 1][j]
                )

    return len(old) + len(new) - 2 * dp[-1][-1]


# Different situations to test
test_cases = [
    # 1. Replace a line
    (["Apple", "Banana"], ["Apple", "Mango"]),

    # 2. Insert a line
    (["Apple", "Orange"], ["Apple", "Banana", "Orange"]),

    # 3. Delete a line
    (["Apple", "Banana", "Orange"], ["Apple", "Orange"]),

    # 4. No changes
    (["Apple", "Banana"], ["Apple", "Banana"]),

    # 5. Completely different files
    (["Apple"], ["Mango"]),

    # 6. Empty old file
    ([], ["Apple", "Banana"]),

    # 7. Empty new file
    (["Apple", "Banana"], []),

    # 8. Repeated lines
    (["A", "B", "A", "C"], ["A", "A", "C"]),

    # 9. Repeated lines with different order
    (["A", "B", "A"], ["A", "A", "B"]),

    # 10. Multiple repeated lines
    (["A", "A", "B", "B"], ["A", "B", "B"]),
]


# Run every test
for number, (old, new) in enumerate(test_cases, 1):

    result = myers_diff(old, new)

    # Reconstruct the new file
    rebuilt = [
        line for operation, line in result
        if operation != "-"
    ]

    assert rebuilt == new, (
        f"Test {number}: Reconstructed file is incorrect"
    )

    # Count actual edits
    actual_changes = sum(
        operation != " " for operation, line in result
    )

    # Calculate the minimum possible edits
    expected_changes = shortest_edit_count(old, new)

    assert actual_changes == expected_changes, (
        f"Test {number}: Expected {expected_changes} edits, "
        f"got {actual_changes}"
    )

    print(f"Test {number}: PASS")


print("\nAll 10 Myers tests passed!")
