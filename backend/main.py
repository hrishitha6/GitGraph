
from pathlib import Path
import subprocess
import csv

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from engine.diff import myers_diff
from engine.patience import patience_diff
from engine.three_way_merge import three_way_merge


app = FastAPI(
    title="GitGraph API",
    description="A Git-compatible merge analysis engine",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Flask repository location
REPOSITORY_PATH = (
    Path(__file__).resolve().parent.parent.parent / "merge-study"
)


class MergeRequest(BaseModel):
    base: list[str]
    ours: list[str]
    theirs: list[str]


def run_git(*args):
    """Run a Git command inside the selected repository."""

    if not REPOSITORY_PATH.is_dir():
        raise HTTPException(
            status_code=500,
            detail=f"Repository not found: {REPOSITORY_PATH}"
        )

    result = subprocess.run(
        ["git", "-C", str(REPOSITORY_PATH), *args],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise HTTPException(
            status_code=500,
            detail=result.stderr.strip() or "Git command failed"
        )

    return result.stdout.strip()


@app.get("/")
def home():
    return {
        "message": "Welcome to GitGraph API!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/repository/summary")
def repository_summary():

    total_commits = int(
        run_git("rev-list", "--all", "--count")
    )

    branches_output = run_git(
        "for-each-ref",
        "--format=%(refname:short)",
        "refs/heads"
    )

    branches = [
        branch for branch in branches_output.splitlines()
        if branch
    ]

    merge_commits = int(
        run_git("rev-list", "--all", "--merges", "--count")
    )

    return {
        "repository": REPOSITORY_PATH.name,
        "total_commits": total_commits,
        "branches": len(branches),
        "merge_commits": merge_commits,
        "branch_names": branches
    }


@app.get("/repository/branches")
def get_branches():

    output = run_git(
        "for-each-ref",
        "--format=%(refname:short)|%(objectname:short)|%(subject)",
        "refs/heads"
    )

    branches = []

    for line in output.splitlines():
        parts = line.split("|", 2)

        if len(parts) == 3:
            branches.append({
                "name": parts[0],
                "commit": parts[1],
                "message": parts[2]
            })

    return {
        "branches": branches
    }


@app.get("/repository/commits")
def get_commits(
    limit: int = Query(default=20, ge=1, le=200)
):

    output = run_git(
        "log",
        "--all",
        f"-{limit}",
        "--date=relative",
        "--format=%H%x1f%s%x1f%an%x1f%ar%x1f%P"
    )

    commits = []

    for line in output.splitlines():
        parts = line.split("\x1f")

        if len(parts) != 5:
            continue

        commit_hash, message, author, time, parents = parts

        commits.append({
            "id": commit_hash[:7],
            "hash": commit_hash,
            "message": message,
            "author": author,
            "time": time,
            "parents": parents.split() if parents else [],
            "type": "merge" if len(parents.split()) > 1 else "normal"
        })

    return {
        "count": len(commits),
        "commits": commits
    }


# Historical replay results
RESULTS_FILE = (
    Path(__file__).resolve().parent.parent
    / "results"
    / "historical_replay_comparison.csv"
)


@app.get("/historical-replay")
def historical_replay():
    if not RESULTS_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail="No historical replay results found. Run historical_replay.py first."
        )

    with RESULTS_FILE.open(
        "r", newline="", encoding="utf-8"
    ) as file:
        rows = list(csv.DictReader(file))

    algorithms = {}

    for name in ("myers", "patience"):
        algorithm_rows = [
            row for row in rows
            if row["algorithm"] == name
        ]

        algorithms[name] = {
            "total_files": len(algorithm_rows),
            "committed_results": {
                status: sum(
                    row["status"] == status
                    for row in algorithm_rows
                )
                for status in (
                    "MATCH", "MISMATCH", "CONFLICT", "SKIP", "ERROR"
                )
            },
            "git_auto_results": {
                status: sum(
                    row["git_auto_status"] == status
                    for row in algorithm_rows
                )
                for status in (
                    "MATCH", "MISMATCH", "MATCH_CONFLICT",
                    "DIFFERENT_CONFLICT", "UNAVAILABLE",
                    "SKIP", "ERROR"
                )
            }
        }

    return {
        "total_files": len(rows),
        "total_commits": len(set(
            row["commit"] for row in rows if row["commit"]
        )),
        "algorithms": algorithms,
        "results": rows
    }

@app.post("/merge")
def merge_files(request: MergeRequest):

    myers_result, myers_conflict = three_way_merge(
        request.base,
        request.ours,
        request.theirs,
        diff_algorithm=myers_diff
    )

    patience_result, patience_conflict = three_way_merge(
        request.base,
        request.ours,
        request.theirs,
        diff_algorithm=patience_diff
    )

    return {
        "myers": {
            "conflict": myers_conflict,
            "merged": myers_result
        },
        "patience": {
            "conflict": patience_conflict,
            "merged": patience_result
        },
        "same_result": (
            myers_result == patience_result
            and myers_conflict == patience_conflict
        )
    }
