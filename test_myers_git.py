
import subprocess
import tempfile
from pathlib import Path

from engine.diff import myers_diff


test_cases = [
    (["Apple", "Banana"], ["Apple", "Mango"]),
    (["Apple", "Orange"], ["Apple", "Banana", "Orange"]),
    (["Apple", "Banana", "Orange"], ["Apple", "Orange"]),
    ([], ["Apple", "Banana"]),
    (["Apple", "Banana"], []),
    (["A", "B", "C"], ["X", "Y", "Z"]),
    (["A", "B", "A"], ["A", "A", "B"]),
]


def compare_with_git(old, new):
    # Run our own Myers algorithm
    result = myers_diff(old, new)

    our_added = sum(1 for op, _ in result if op == "+")
    our_deleted = sum(1 for op, _ in result if op == "-")

    # Create temporary files for real Git
    with tempfile.TemporaryDirectory() as folder:
        old_path = Path(folder) / "old.txt"
        new_path = Path(folder) / "new.txt"

        old_path.write_text("\n".join(old) + ("\n" if old else ""))
        new_path.write_text("\n".join(new) + ("\n" if new else ""))

        git_result = subprocess.run(
            [
                "git", "diff",
                "--no-index",
                "--diff-algorithm=myers",
                "--numstat",
                str(old_path),
                str(new_path),
            ],
            capture_output=True,
            text=True,
        )

        if git_result.returncode not in (0, 1):
            raise RuntimeError(git_result.stderr)

        if git_result.stdout.strip():
            fields = git_result.stdout.strip().split("\t")
            git_added = int(fields[0])
            git_deleted = int(fields[1])
        else:
            git_added = 0
            git_deleted = 0

    return (
        our_added == git_added
        and our_deleted == git_deleted
    )


for number, (old, new) in enumerate(test_cases, start=1):
    if compare_with_git(old, new):
        print(f"Test {number}: PASS")
    else:
        print(f"Test {number}: FAIL")

print("Git comparison finished.")
