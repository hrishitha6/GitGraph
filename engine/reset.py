from engine.objects import (
    get_current_branch,
    update_branch
)


def reset_soft(commit_hash):
    branch = get_current_branch()

    if branch is None:
        raise Exception("No branch is currently active")

    update_branch(branch, commit_hash)

    print("Branch reset successfully!")