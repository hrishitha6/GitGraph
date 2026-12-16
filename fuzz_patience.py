
import random
import subprocess
import tempfile
from pathlib import Path

from engine.patience import patience_diff

random.seed(42)

LINES = ["Apple", "Banana", "Orange", "Mango", "Grapes"]
TOTAL_TESTS = 200


def git_patience_counts(old, new, directory):
    """Get insertion/deletion counts from Git's patience diff."""

    old_path = directory / "old.txt"
    new_path = directory / "new.txt"

    old_path.write_text(
        "\n".join(old) + ("\n" if old else ""),
        encoding="utf-8"
    )
    new_path.write_text(
        "\n".join(new) + ("\n" if new else ""),
        encoding="utf-8"
    )

    result = subprocess.run(
        [
            "git", "diff", "--no-index",
            "--patience", "--numstat",
            str(old_path), str(new_path)
        ],
        capture_output=True,
        text=True
    )

    # Git returns exit code 1 when differences are found.
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr)

    if not result.stdout.strip():
        return 0, 0

    parts = result.stdout.strip().split("\t")

    return int(parts[0]), int(parts[1])


def check_case(old, new, directory):
    edits = patience_diff(old, new)

    # Reconstruct both original and modified files.
    rebuilt_old = [
        line for operation, line in edits
        if operation in (" ", "-")
    ]

    rebuilt_new = [
        line for operation, line in edits
        if operation in (" ", "+")
    ]

    if rebuilt_old != old:
        return False, "Old-file reconstruction failed", None

    if rebuilt_new != new:
        return False, "New-file reconstruction failed", None

    # Count our insertions and deletions.
    our_additions = sum(
        operation == "+" for operation, _ in edits
    )
    our_deletions = sum(
        operation == "-" for operation, _ in edits
    )

    # Compare edit counts with real Git.
    git_additions, git_deletions = git_patience_counts(
        old, new, directory
    )

    counts_match = (
        our_additions == git_additions
        and our_deletions == git_deletions
    )

    return True, "OK", counts_match


def main():
    passed_tests = 0
    git_count_matches = 0
    git_count_differences = 0

    with tempfile.TemporaryDirectory() as temp_dir:
        directory = Path(temp_dir)

        for test_number in range(1, TOTAL_TESTS + 1):
            old = random.choices(
                LINES, k=random.randint(0, 12)
            )
            new = random.choices(
                LINES, k=random.randint(0, 12)
            )

            try:
                passed, reason, counts_match = check_case(
                    old, new, directory
                )
            except Exception as error:
                print(f"FAILED test {test_number}: {error}")
                print("Old:", old)
                print("New:", new)
                return

            if not passed:
                print(f"FAILED test {test_number}: {reason}")
                print("Old:", old)
                print("New:", new)
                return

            passed_tests += 1

            if counts_match:
                git_count_matches += 1
            else:
                git_count_differences += 1

    print(f"All {passed_tests} random tests passed!")
    print("Old-file reconstruction: PASS")
    print("New-file reconstruction: PASS")
    print(f"Git patience edit-count matches: {git_count_matches}")
    print(f"Git patience edit-count differences: {git_count_differences}")


if __name__ == "__main__":
    main()
