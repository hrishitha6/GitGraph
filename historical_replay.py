
import argparse
import csv
import subprocess
from pathlib import Path
import shutil

from engine.diff import myers_diff
from engine.patience import patience_diff
from engine.three_way_merge import three_way_merge


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent / "merge-study"
COMMIT_FILE = ROOT / "merge_commits.txt"
RESULTS_DIR = ROOT / "results"

GIT = shutil.which("git")

if GIT is None:
    raise RuntimeError("Git was not found. Make sure Git is installed.")


def git(*args):
    """Run a Git command inside the historical repository."""
    result = subprocess.run(
        [GIT, *args],
        cwd=REPO,
        capture_output=True,
        check=True
    )
    return result.stdout


def get_file(revision, path):
    """Read a file from a specific Git revision."""
    try:
        size = int(
            git("cat-file", "-s", f"{revision}:{path}").decode().strip()
        )

        if size > 1_000_000:
            return None

        content = git("show", f"{revision}:{path}")
        return content.decode("utf-8").splitlines()

    except (subprocess.CalledProcessError, UnicodeDecodeError):
        return None


def get_git_auto_tree(parent1, parent2):
    """Get the tree produced by Git's automatic merge."""

    result = subprocess.run(
        [
            GIT,
            "merge-tree",
            "--write-tree",
            parent1,
            parent2
        ],
        cwd=REPO,
        capture_output=True,
        text=True
    )

    output_lines = result.stdout.splitlines()

    if not output_lines:
        return None

    tree_hash = output_lines[0].strip()

    # A valid Git tree hash must be hexadecimal.
    if not tree_hash or not all(
        char in "0123456789abcdef" for char in tree_hash
    ):
        return None

    return tree_hash


def get_git_auto_conflict_paths(parent1, parent2):
    """Return file paths that Git reports as merge conflicts."""

    result = subprocess.run(
        [
            GIT,
            "merge-tree",
            "--write-tree",
            parent1,
            parent2
        ],
        cwd=REPO,
        capture_output=True,
        text=True
    )

    conflict_paths = set()

    for line in result.stdout.splitlines():
        if "CONFLICT" in line and "Merge conflict in " in line:
            path = line.split("Merge conflict in ", 1)[1]
            conflict_paths.add(path.strip())

    return conflict_paths

def get_genuine_merge_commits(limit):
    """Select genuine two-parent merges from the candidate list."""

    candidates = COMMIT_FILE.read_text().splitlines()
    selected = []

    for commit in candidates:
        try:
            parent_line = git(
                "rev-list", "--parents", "-n", "1", commit
            ).decode().strip().split()

            parents = parent_line[1:]

            if len(parents) != 2:
                continue

            parent1, parent2 = parents

            base = git(
                "merge-base", parent1, parent2
            ).decode().strip()

            if base != parent1 and base != parent2:
                selected.append(commit)

            if len(selected) == limit:
                break

        except subprocess.CalledProcessError:
            continue

    return selected

def get_candidate_files(commit):
    """Find files changed by a merge commit."""
    output = git(
        "diff-tree",
        "--no-commit-id",
        "--name-only",
        "-r",
        "-m",
        commit
    ).decode("utf-8")

    return sorted(set(output.splitlines()))



def replay_commit(commit, algorithm_name, diff_algorithm):
    """Compare GitGraph with Git's automatic and committed merge results."""

    parent_line = git(
        "rev-list", "--parents", "-n", "1", commit
    ).decode().strip().split()

    parents = parent_line[1:]

    if len(parents) != 2:
        return [{
            "algorithm": algorithm_name,
            "commit": commit,
            "file": "",
            "status": "SKIP",
            "git_auto_status": "SKIP",
            "reason": "Not a two-parent merge"
        }]

    parent1, parent2 = parents
    base = git("merge-base", parent1, parent2).decode().strip()

    if base in (parent1, parent2):
        return [{
            "algorithm": algorithm_name,
            "commit": commit,
            "file": "",
            "status": "SKIP",
            "git_auto_status": "SKIP",
            "reason": "No genuine branch divergence"
        }]

    auto_tree = get_git_auto_tree(parent1, parent2)

    if auto_tree is None:
        return [{
            "algorithm": algorithm_name,
            "commit": commit,
            "file": "",
            "status": "ERROR",
            "git_auto_status": "ERROR",
            "reason": "Could not retrieve Git automatic merge tree"
        }]

    auto_conflict_paths = get_git_auto_conflict_paths(parent1, parent2)

    results = []

    for path in get_candidate_files(commit):
        base_lines = get_file(base, path)
        ours_lines = get_file(parent1, path)
        theirs_lines = get_file(parent2, path)
        actual_lines = get_file(commit, path)

        if any(
            lines is None
            for lines in (
                base_lines,
                ours_lines,
                theirs_lines,
                actual_lines
            )
        ):
            continue

        merged, conflict = three_way_merge(
            base_lines,
            ours_lines,
            theirs_lines,
            diff_algorithm=diff_algorithm
        )

        # Compare GitGraph with the final committed result.
        if conflict:
            status = "CONFLICT"
        elif merged == actual_lines:
            status = "MATCH"
        else:
            status = "MISMATCH"

        # Compare GitGraph with Git's automatic merge.
        if path in auto_conflict_paths:
            git_auto_status = (
                "MATCH_CONFLICT"
                if conflict
                else "DIFFERENT_CONFLICT"
            )
        else:
            auto_lines = get_file(auto_tree, path)

            if auto_lines is None:
                git_auto_status = "UNAVAILABLE"
            elif conflict:
                git_auto_status = "DIFFERENT_CONFLICT"
            elif merged == auto_lines:
                git_auto_status = "MATCH"
            else:
                git_auto_status = "MISMATCH"

        results.append({
            "algorithm": algorithm_name,
            "commit": commit,
            "file": path,
            "status": status,
            "git_auto_status": git_auto_status,
            "reason": "Compared against automatic and committed merge"
        })

    if not results:
        return [{
            "algorithm": algorithm_name,
            "commit": commit,
            "file": "",
            "status": "SKIP",
            "git_auto_status": "SKIP",
            "reason": "No suitable text file found"
        }]

    return results


def main(limit):
    if not REPO.exists():
        raise FileNotFoundError(f"Repository not found: {REPO}")

    commits = get_genuine_merge_commits(limit)

    RESULTS_DIR.mkdir(exist_ok=True)

    algorithms = [
        ("myers", myers_diff),
        ("patience", patience_diff)
    ]

    results = []

    print(
        f"Starting replay for {len(commits)} commits "
        f"using {len(algorithms)} algorithms...\n"
    )

    for index, commit in enumerate(commits, start=1):
        for algorithm_name, diff_algorithm in algorithms:
            try:
                algorithm_results = replay_commit(
                    commit,
                    algorithm_name,
                    diff_algorithm
                )

            except subprocess.CalledProcessError:
                algorithm_results = [{
                    "algorithm": algorithm_name,
                    "commit": commit,
                    "file": "",
                    "status": "ERROR",
                    "reason": "Git command failed",
                    "git_auto_status": "ERROR",
                }]

            results.extend(algorithm_results)

        print(f"[{index}/{len(commits)}] {commit[:10]} completed")

    output_file = RESULTS_DIR / "historical_replay_comparison.csv"

    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "algorithm",
                "commit",
                "file",
                "status",
                "git_auto_status",
                "reason"
            ]
        )
        writer.writeheader()
        writer.writerows(results)

    print("\nReplay comparison summary")
    print("-------------------------")

    for algorithm_name, _ in algorithms:
        print(f"\n{algorithm_name.upper()}")

        algorithm_results = [
            result for result in results
            if result["algorithm"] == algorithm_name
        ]

        print("Against final committed merge:")
        for status in ("MATCH", "MISMATCH", "CONFLICT", "SKIP", "ERROR"):
            count = sum(
                result["status"] == status
                for result in algorithm_results
            )
            print(f"{status}: {count}")

        print("Against Git automatic merge:")
        for status in (
            "MATCH",
            "MISMATCH",
            "MATCH_CONFLICT",
            "DIFFERENT_CONFLICT",
            "UNAVAILABLE",
            "SKIP",
            "ERROR"
        ):
            count = sum(
                result["git_auto_status"] == status
                for result in algorithm_results
            )
            print(f"{status}: {count}")

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Number of historical merge commits to replay"
    )

    args = parser.parse_args()
    main(args.limit)
