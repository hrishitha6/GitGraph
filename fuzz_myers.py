
import random
import subprocess
import tempfile
from pathlib import Path

from engine.diff import myers_diff

random.seed(42)

LINES = ["Apple", "Banana", "Orange", "Mango", "Grapes"]


def git_edit_counts(old, new):
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)

        old_path = folder / "old.txt"
        new_path = folder / "new.txt"

        old_path.write_text("\n".join(old) + ("\n" if old else ""))
        new_path.write_text("\n".join(new) + ("\n" if new else ""))

        result = subprocess.run(
            [
                "git", "diff", "--no-index",
                "--no-color", "--no-ext-diff",
                "--unified=0",
                "--diff-algorithm=myers",
                "--minimal",
                str(old_path), str(new_path)
            ],
            capture_output=True,
            text=True
        )

        if result.returncode not in (0, 1):
            raise RuntimeError(result.stderr)

        added = 0
        deleted = 0

        for line in result.stdout.splitlines():
            if line.startswith("+++") or line.startswith("---"):
                continue
            if line.startswith("+"):
                added += 1
            elif line.startswith("-"):
                deleted += 1

        return added, deleted


def check_case(old, new):
    edits = myers_diff(old, new)

    # Check that the diff reconstructs the new file.
    rebuilt_new = [
        line for operation, line in edits
        if operation in (" ", "+")
    ]

    if rebuilt_new != new:
        return False, "New-file reconstruction failed"

    # Check that unchanged and deleted lines reconstruct the old file.
    rebuilt_old = [
        line for operation, line in edits
        if operation in (" ", "-")
    ]

    if rebuilt_old != old:
        return False, "Old-file reconstruction failed"

    our_added = sum(1 for op, _ in edits if op == "+")
    our_deleted = sum(1 for op, _ in edits if op == "-")

    # Calculate the minimum possible edit count using dynamic programming.
    rows = len(old) + 1
    cols = len(new) + 1

    dp = [[0] * cols for _ in range(rows)]

    for i in range(len(old) - 1, -1, -1):
        for j in range(len(new) - 1, -1, -1):
            if old[i] == new[j]:
                dp[i][j] = 1 + dp[i + 1][j + 1]
            else:
                dp[i][j] = max(
                    dp[i + 1][j],
                    dp[i][j + 1]
                )

    expected_edits = len(old) + len(new) - 2 * dp[0][0]
    our_edits = our_added + our_deleted

    if our_edits != expected_edits:
        return False, (
            f"Not shortest! Expected {expected_edits}, "
            f"got {our_edits}"
        )

    # Compare the edit counts against real Git.
    git_added, git_deleted = git_edit_counts(old, new)

    if our_added != git_added or our_deleted != git_deleted:
        return False, (
            f"Git mismatch! GitGraph: +{our_added}/-{our_deleted}, "
            f"Git: +{git_added}/-{git_deleted}"
        )

    return True, "OK"


for test_number in range(1, 201):
    old = random.choices(LINES, k=random.randint(0, 12))
    new = random.choices(LINES, k=random.randint(0, 12))

    passed, reason = check_case(old, new)

    if not passed:
        print(f"FAILED test {test_number}: {reason}")
        print("Old:", old)
        print("New:", new)
        break
else:
    print("All 200 random tests passed!")
    print("Reconstruction: PASS")
    print("Shortest edit count: PASS")
    print("Real Git comparison: PASS")
